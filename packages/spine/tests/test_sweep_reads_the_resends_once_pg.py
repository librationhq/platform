"""How often the sweep for the unreached reads the resends and the notices does
not rest on a guess of the server, and nobody's answer changes by it.

`derive_unreached` asks of a delivery whether it was sent a second time. The
sweep reads the seals that say so once, in a step of its own, and does not show
the server which campus it asks for. A call that names a notice asks row by row
as before, which makes it the judge of the sweep's answer here
(`TheSameAnswer`).

What it costs is counted in rows the plan looked at, never in time. Every
campus is seeded directly, with fictional people only."""
import json
import random
import re
import unittest
import uuid
from unittest import mock

import psycopg
from psycopg.conninfo import make_conninfo

from packages.spine.notify import restore_reach as rr
from packages.spine.notify.restore_reach import derive_unreached
from packages.spine.tests import db_util
from packages.spine.tests._approver_seed import seed_approver_cur

ASKED = "GROUP BY d.notice_id, d.recipient_ref"
RESENT = "delivery.resent_on_ambiguity"
CANCELLED = "cancelled: sms delivered first"
GOT = "gateway_accepted"


def _nodes(plan):
    yield plan
    for child in plan.get("Plans", ()):
        yield from _nodes(child)


class _Campus:
    """One campus seeded row by row: notices with a signed snapshot, an
    approval and delivery rows."""

    def __init__(self, conn, slug):
        self.conn, self.tenant, self.refs = conn, str(uuid.uuid4()), {}
        self.one("INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                 "synthetic) VALUES (%s,%s,'Resend College',true) "
                 "RETURNING 1", self.tenant, f"{slug}-{self.tenant[:8]}")
        self.one("SELECT set_config('app.tenant_id',%s,false)", self.tenant)
        with conn.cursor() as cur:
            seed_approver_cur(cur, self.tenant, "ops-lead")

    def one(self, query, *values):
        return str(self.conn.execute(query, values).fetchone()[0])

    def notice(self, people, *, state="notice_resolved", rows=None):
        """`people`: name -> high need. `rows`: (name, channel, state, minutes
        since the provider took it or None, detail); by default everyone's
        email bounced."""
        t = self.tenant
        for name in people.keys() - self.refs.keys():
            self.refs[name] = self.one(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,'space-1','residence',now(),"
                "'sis.housing',now(),now()) RETURNING membership_id", t, name)
        with self.conn.transaction():
            card = self.one("INSERT INTO spine.cards (tenant_id, base) VALUES "
                            "(%s,'triaged') RETURNING card_id", t)
            self.one("INSERT INTO spine.audiences (tenant_id, card_id, "
                     "audience_idx, status) VALUES (%s,%s,0,'served') "
                     "RETURNING 1", t, card)
            snapshot = self.one(
                "INSERT INTO spine.impact_snapshots (tenant_id, card_id, "
                "criteria_version, graph_release_ref, memberships_digest, "
                "threshold_versions, recipient_count, inclusion_traces) "
                "VALUES (%s,%s,'v0','meridian-ridge-graph/v0','\\x00','{}',"
                "%s,%s) RETURNING snapshot_id", t, card, len(people),
                json.dumps([{"reason_refs": [self.refs[n]], "high_need": h}
                            for n, h in people.items()]))
            approval = self.one(
                "INSERT INTO spine.approvals (tenant_id, card_id, "
                "approver_ref, reason, rendering_hash, artifact) VALUES "
                "(%s,%s,'dean-rivera','the outage affects them','\\x00',%s) "
                "RETURNING approval_id", t, card,
                json.dumps({"snapshot_id": snapshot}))
            notice = self.one(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, "
                "state, owner_ref, approval_id, expiry) VALUES "
                "(%s,%s,0,%s,'ops-lead',%s,now()) RETURNING notice_id",
                t, card, state, approval)
        for name, channel, leg, minutes, detail in (
                [(n, "email", "failed", 90, "dlr:failed") for n in people]
                if rows is None else rows):
            self.one(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state, detail, "
                "accepted_at) VALUES (%s,%s,%s,%s,'reader@example.edu',%s,%s,"
                "now() - %s * interval '1 minute') RETURNING 1",
                t, notice, name, channel, leg, detail, minutes)
        return notice


class _Case(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)

    def setUp(self):
        self.campus = _Campus(self.owner, "resent")

    def app(self, cursor=psycopg.Cursor, **kw):
        """A connection as the shipped role, for this campus."""
        conn = psycopg.connect(
            make_conninfo(db_util.DSN, options="-c role=spine_app"),
            cursor_factory=cursor, autocommit=True, **kw)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id',%s,false)",
                     (self.campus.tenant,))
        return conn

    def seeing_all(self, tenant):
        """One the row policy does not bind, set to one campus."""
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
        return conn

    def listening(self, **kw):
        """An app connection that keeps the sweep's first question."""
        case = self

        class Listening(psycopg.Cursor):
            def execute(self, query, params=None, **k):
                if ASKED in str(query):
                    case.question = (str(query), params)
                return super().execute(query, params, **k)
        return self.app(Listening, **kw)

    def derive(self, conn=None, notice=None):
        return derive_unreached(conn or self.app(), notice_id=notice,
                                tenant_id=self.campus.tenant)

    def seal(self, card, payload, home):
        """The seal of a resend, in the staging table or in the chain."""
        t = self.campus.tenant
        if home == "staging":
            self.owner.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s,%s,%s,%s)",
                (t, card, RESENT, json.dumps(payload)))
        else:
            self.owner.execute(
                "INSERT INTO spine.events (tenant_id, seq, card_id, literal, "
                "actor_type, actor_ref, payload, canonical_bytes, row_hash) "
                "SELECT %s, coalesce(max(seq), 0) + 1, %s, %s, 'system_job', "
                "'spine', %s, '\\x00', '\\x00' FROM spine.events "
                "WHERE tenant_id = %s", (t, card, RESENT, json.dumps(payload),
                                         t))


class WhatItLooksAt(_Case):
    def year(self, cards, people):
        """Finished notices, one to a card: everybody has the text, so every
        email was cancelled. And what each card sealed in the chain."""
        t = self.campus.tenant
        first = self.campus.notice({"m0": False}, rows=[])
        with self.owner.transaction():
            for table, more, values in (
                    ("cards", "base", "'triaged'"),
                    ("audiences", "audience_idx, status", "0, 'served'")):
                self.owner.execute(
                    f"INSERT INTO spine.{table} (tenant_id, card_id, {more}) "
                    f"SELECT %s, md5(%s || c::text)::uuid, {values} "
                    "FROM generate_series(1, %s) c", (t, t, cards))
            self.owner.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, "
                "state, owner_ref, approval_id, expiry) SELECT tenant_id, "
                "md5(%s || c::text)::uuid, 0, state, owner_ref, approval_id, "
                "expiry FROM spine.notices, generate_series(1, %s) c "
                "WHERE notice_id = %s", (t, cards, first))
        self.owner.execute(
            "INSERT INTO spine.delivery_projections (tenant_id, notice_id, "
            "recipient_ref, channel, endpoint, state, detail, accepted_at) "
            "SELECT tenant_id, notice_id, 'm' || p, channel, "
            "'reader@example.edu', CASE channel WHEN 'sms' THEN %s "
            "  ELSE 'endpoint_suppressed' END, CASE channel WHEN 'email' "
            "  THEN %s END, now() FROM spine.notices, "
            "generate_series(1, %s) p, unnest(ARRAY['sms','email']) channel "
            "WHERE tenant_id = %s", (GOT, CANCELLED, people, t))
        self.owner.execute(
            "INSERT INTO spine.events (tenant_id, seq, card_id, literal, "
            "actor_type, actor_ref, payload, canonical_bytes, row_hash) "
            "SELECT %s, row_number() OVER (), md5(%s || c::text)::uuid, "
            "'delivery.state_changed', 'system_job', 'spine', "
            "jsonb_build_object('padding', repeat('x', 300)), '\\x00', "
            "'\\x00' FROM generate_series(1, %s) c, generate_series(1, 60)",
            (t, t, cards))

    def resent(self, people):
        """One notice whose texts all got no answer and were sent once more,
        each with its seal in both homes. Then all arrived and it ended; of
        every tenth email nobody knows what became of it."""
        t = self.campus.tenant
        n = self.campus.notice({"m0": False}, rows=[])
        self.owner.execute(
            "INSERT INTO spine.delivery_projections (tenant_id, notice_id, "
            "recipient_ref, channel, endpoint, state, attempt_count, detail, "
            "accepted_at) SELECT %s, %s, 'r' || p, channel, "
            "'reader@example.edu', CASE WHEN channel = 'sms' THEN %s "
            "  WHEN p %% 10 = 0 THEN 'outcome_ambiguous' "
            "  ELSE 'endpoint_suppressed' END, CASE channel WHEN 'sms' THEN 2 "
            "  ELSE 1 END, CASE WHEN channel = 'email' AND p %% 10 > 0 "
            "  THEN %s END, now() "
            "FROM generate_series(1, %s) p, "
            "unnest(ARRAY['sms','email']) channel",
            (t, n, GOT, CANCELLED, people))
        sealed = (" FROM spine.delivery_projections d JOIN spine.notices n "
                  "USING (tenant_id, notice_id) WHERE d.notice_id = %s "
                  "AND d.channel = 'sms'")
        what = "jsonb_build_object('delivery_id', d.delivery_id::text)"
        self.owner.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            f"payload) SELECT d.tenant_id, n.card_id, '{RESENT}', {what}"
            + sealed, (n,))
        self.owner.execute(
            "INSERT INTO spine.events (tenant_id, seq, card_id, literal, "
            "actor_type, actor_ref, payload, canonical_bytes, row_hash) "
            "SELECT d.tenant_id, 1000000 + row_number() OVER (), n.card_id, "
            f"'{RESENT}', 'system_job', 'spine', {what}, '\\x00', '\\x00'"
            + sealed, (n,))

    def known(self):
        for table in ("cards", "notices", "delivery_projections",
                      "event_staging", "events"):
            self.owner.execute(f"VACUUM ANALYZE spine.{table}")

    def plans(self):
        """The plan made for the sweep's values, and the one its connection
        keeps for all values; both run, everybody being reached."""
        conn = self.listening(prepare_threshold=0)
        conn.execute("SET plan_cache_mode = force_generic_plan")
        self.assertEqual(self.derive(conn), [])
        text, params = self.question
        [(name,)] = conn.execute(
            "SELECT name FROM pg_prepared_statements WHERE "
            "position(%s IN statement) > 0 AND name LIKE '\\_pg3%%'",
            (ASKED,)).fetchall()
        # the driver numbers the values as they first appear
        order = dict.fromkeys(re.findall(r"%\((\w+)\)s", text))
        kept = f"EXECUTE {name} (" + ", ".join(
            f"%({value})s" for value in order) + ")"
        with psycopg.ClientCursor(conn) as cur:
            for which, mode, asks in (("made for its values", "custom", text),
                                      ("kept for all", "generic", kept)):
                cur.execute(f"SET plan_cache_mode = force_{mode}_plan")
                cur.execute("EXPLAIN (ANALYZE, TIMING OFF, FORMAT JSON) "
                            + asks, params, prepare=False)
                yield which, cur.fetchone()[0][0]["Plan"]

    def grows_with_the_people(self, seed, few, many):
        """`seed(size)` for two sizes, the second three times the first: the
        rows looked at may not grow by much more than that."""
        looked = {}
        for size in (few, many):
            self.campus = _Campus(self.owner, "resent")
            seed(size)
            for which, plan in self.plans():
                looked.setdefault(which, []).append(sum(
                    n["Actual Loops"] * (
                        n["Actual Rows"] + n.get("Rows Removed by Filter", 0)
                        + n.get("Rows Removed by Join Filter", 0))
                    for n in _nodes(plan)))
                with self.subTest(which, size=size):
                    for table in ("event_staging", "events"):
                        self.assertLessEqual(
                            sum(n["Actual Loops"] for n in _nodes(plan)
                                if n.get("Relation Name") == table), 1,
                            f"the seals in {table} were read more than once")
        for which, (small, large) in looked.items():
            with self.subTest(which):
                self.assertLess(large, 4 * small, looked)

    def test_an_old_notice_whose_texts_were_all_sent_a_second_time(self):
        """It is over and everybody has it, and yet every sweep asks about
        her other channel, cancelled or without an answer, whether it was
        sent again."""
        def seed(people):
            self.year(100, 12)
            self.resent(people)
            self.known()
        self.grows_with_the_people(seed, 300, 900)

    def test_notices_the_statistics_do_not_know(self):
        """A campus has just moved in, or their statistics are old: 300
        notices the server knows nothing of. Everybody was reached, and
        nothing was sent twice."""
        self.year(200, 12)
        self.known()
        self.grows_with_the_people(lambda cards: self.year(cards, 10),
                                   100, 300)

    def test_such_a_campus_with_such_a_notice(self):
        self.year(200, 12)
        self.known()

        def seed(people):
            self.year(people // 10, 10)
            self.resent(people)
        self.grows_with_the_people(seed, 300, 900)


class TheSameAnswer(_Case):
    STATES = ("outcome_ambiguous", "outcome_ambiguous", "outcome_ambiguous",
              "endpoint_suppressed", "endpoint_suppressed",
              "endpoint_suppressed", "dispatched", "queued", "failed", GOT)
    WORDS = (CANCELLED, "notice resolved: never sent", "no_endpoint",
             "held for the night — notice resolved: never sent", "opted_out",
             f"held for the night — {CANCELLED}", "declaration_revoked")

    def history(self, rng):
        """Notices in every state, and seals of every kind a jsonb can hold:
        in one home or both, of this row or another, or of nothing."""
        c = self.campus
        for _ in range(25):
            people = rng.sample("abcdefgh", rng.randint(1, 4))
            rows = []
            for name in people:
                for channel in ("sms", "email")[:rng.choice((1, 2, 2))]:
                    state = rng.choice(self.STATES)
                    rows.append((name, channel, state, None if state in (
                        "queued", "endpoint_suppressed")
                        else rng.choice((5, 45, 500)), rng.choice(self.WORDS)
                        if state == "endpoint_suppressed" else None))
            n = c.notice({name: rng.random() < .3 for name in people},
                         rows=rows, state=rng.choice((
                             "notice_active", "dispatching",
                             "notice_resolved", "expired", "withdrawn")))
            self.owner.execute(
                "UPDATE spine.notices SET urgency = %s, harm_correction = %s "
                "WHERE notice_id = %s", (rng.choice(
                    (None, "routine", "urgent")), rng.random() < .2, n))
        rows = self.owner.execute(
            "SELECT d.delivery_id::text, n.card_id::text FROM "
            "spine.delivery_projections d JOIN spine.notices n "
            "USING (tenant_id, notice_id) WHERE d.tenant_id = %s ORDER BY "
            "d.recipient_ref, d.channel, n.created_at, d.delivery_id",
            (c.tenant,)).fetchall()
        for i, (delivery, card) in enumerate(rows):
            self.owner.execute(
                "UPDATE spine.delivery_projections SET attempt_count = %s "
                "WHERE delivery_id = %s", (rng.choice((0, 1, 1, 2)), delivery))
            for _ in range(rng.choice((0, 0, 1, 2))):
                self.seal(card if rng.random() < .8 else rng.choice(rows)[1],
                          rng.choice([{"delivery_id": delivery}] * 6 + [
                              {"delivery_id": delivery.upper()},
                              {"delivery_id": rng.choice(rows)[0]},
                              {"delivery_id": None}, {"delivery_id": i}, {},
                              {"delivery_id": [delivery]}, [delivery],
                              {"delivery_id": ""}, delivery, None]),
                          rng.choice(("staging", "events")))

    def test_the_sweep_says_what_each_notice_says_when_it_is_named(self):
        """The named call asks the chain row by row, as the sweep did."""
        told_apart = 0
        for seed in range(8):
            with self.subTest(seed=seed):
                self.campus = _Campus(self.owner, "resent")
                self.history(random.Random(seed))
                conn = self.app()
                named = [row for (n,) in self.owner.execute(
                    "SELECT notice_id::text FROM spine.notices "
                    "WHERE tenant_id = %s ORDER BY notice_id",
                    (self.campus.tenant,)).fetchall()
                    for row in self.derive(conn, n)]
                self.assertEqual(self.derive(conn), named)
                with mock.patch.object(rr, "_WAS_RESENT", "false"):
                    told_apart += self.derive(conn) != named
        self.assertGreater(told_apart, 4, "the seals decide nothing here")

    def test_a_campus_without_a_single_seal(self):
        """The list of the resent is then no list at all, and still an
        answer: an unknown outcome under way is not closed by it."""
        self.campus.notice({"a": False}, state="notice_active", rows=[
            ("a", "sms", "outcome_ambiguous", 5, None)])
        self.assertEqual(self.derive(), [])
        [(delivery, card)] = self.owner.execute(
            "SELECT d.delivery_id::text, n.card_id FROM "
            "spine.delivery_projections d JOIN spine.notices n "
            "USING (tenant_id, notice_id) WHERE d.tenant_id = %s",
            (self.campus.tenant,)).fetchall()
        for home in ("events", "staging"):
            with self.subTest(home):
                self.seal(card, {"delivery_id": delivery}, home)
                self.assertEqual([(r["member_ref"], r["reason"])
                                  for r in self.derive()],
                                 [("a", "outcome_unknown")])

    def test_a_seal_the_fold_is_sealing_into_the_chain_is_seen(self):
        """The fold copies a staged seal into the chain and marks the staged
        one; it takes nothing away. Before it, while it has done one half or
        both and not yet committed, and after it, the seal counts."""
        t = self.campus.tenant
        self.campus.notice({"a": False}, state="notice_active", rows=[
            ("a", "sms", "outcome_ambiguous", 5, None)])
        [(delivery, card)] = self.owner.execute(
            "SELECT d.delivery_id::text, n.card_id FROM "
            "spine.delivery_projections d JOIN spine.notices n "
            "USING (tenant_id, notice_id) WHERE d.tenant_id = %s",
            (t,)).fetchall()
        conn = self.app()

        def seen(when):
            with self.subTest(when):
                self.assertEqual(
                    [r["reason"] for r in self.derive(conn)],
                    ["outcome_unknown"])
        self.seal(card, {"delivery_id": delivery}, "staging")
        seen("staged")
        with self.owner.transaction():
            self.seal(card, {"delivery_id": delivery}, "events")
            seen("copied, not committed")
            self.owner.execute(
                "UPDATE spine.event_staging SET folded = true WHERE "
                "tenant_id = %s AND literal = %s", (t, RESENT))
            seen("marked, not committed")
        seen("sealed")

    def test_a_seal_the_fold_refused_still_counts(self):
        """The fold marks it like one it has sealed, and it never reaches the
        chain (`staging_quarantine`). It was sent again all the same."""
        self.campus.notice({"a": False}, state="notice_active", rows=[
            ("a", "sms", "outcome_ambiguous", 5, None)])
        [(delivery, card, n)] = self.owner.execute(
            "SELECT d.delivery_id::text, n.card_id, n.notice_id::text FROM "
            "spine.delivery_projections d JOIN spine.notices n "
            "USING (tenant_id, notice_id) WHERE d.tenant_id = %s",
            (self.campus.tenant,)).fetchall()
        self.assertEqual(self.derive(), [])
        self.seal(card, {"delivery_id": delivery}, "staging")
        self.owner.execute("UPDATE spine.event_staging SET folded = true "
                           "WHERE tenant_id = %s", (self.campus.tenant,))
        for asked in (None, n):
            with self.subTest(asked=asked):
                self.assertEqual([(r["member_ref"], r["reason"])
                                  for r in self.derive(notice=asked)],
                                 [("a", "outcome_unknown")])

    def test_a_connection_that_may_see_every_campus_gets_one(self):
        """The row policy does not help here: the question itself names the
        campus, and a named notice's question is the one it always was."""
        mine = self.campus
        n = mine.notice({"a": False})
        self.campus = _Campus(self.owner, "next-door")
        theirs = self.campus.notice({"b": False})
        for campus, notice, name in ((mine, n, "a"),
                                     (self.campus, theirs, "b")):
            conn = self.seeing_all(campus.tenant)
            [(seen,)] = conn.execute("SELECT count(DISTINCT tenant_id) FROM "
                                     "spine.delivery_projections").fetchall()
            self.assertGreater(seen, 1, "it may see both")
            self.assertEqual(
                [(r["notice_id"], r["member_ref"]) for r in derive_unreached(
                    conn, tenant_id=campus.tenant)], [(notice, name)])
        self.derive(self.listening(), notice=theirs)
        self.assertTrue(self.question[0].startswith("SELECT d.notice_id"))
        self.assertIn(rr._RESEND_SEALED, self.question[0])
        self.derive(self.listening())
        self.assertNotIn(rr._RESEND_SEALED, self.question[0])


if __name__ == "__main__":
    unittest.main()
