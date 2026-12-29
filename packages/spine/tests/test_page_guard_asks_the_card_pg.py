"""Writing down an emergency page reads that emergency's card, not the campus's
whole history (the migration `the_page_guard_asks_the_card`).

0127's `eh_staging_guard` asks, before an emergency's fact is staged, whether the
same fact was staged before. It asked by the fact's name and its payload alone,
so the one insert that wakes a human read every page the campus had ever sent,
and the hand-off cuts a statement off after two seconds (`triage/handoff.py`,
`_start`).

Named failures, each with its witness here:
  * the rows read for one new emergency grow with the campus's history (test 1);
  * a fact 0127 refuses is admitted once the question names the card (test 2:
    every case is put to 0127's own text as well, and the answers compared);
  * two workers at once stage one page's fact twice (test 3).

The product's own acts are driven (`handoff._discover`, `_page_owed`,
`_page_stale`, `paging.acknowledge_page`) as `spine_app`, under row-level
security. Rows are counted, never time. Fictional data only.
"""
import importlib
import json
import pathlib
import threading
import unittest
from uuid import uuid4

import psycopg
from psycopg.conninfo import make_conninfo

from packages.spine.tests import db_util
from packages.spine.tests.governed_handoff_common import (
    cutc_on,
    handoff_isolated_store_fixture,
)

APP_DSN = make_conninfo(db_util.DSN, options="-c role=spine_app")
WORDS = "Smoke is pouring out of the ceiling of the Aspen lobby and someone is trapped"
ONCALL = "fictional-page-guard-oncall"
FIRST = pathlib.Path(__file__).resolve().parents[3] / "db" / "migrations" / \
    "0127_governed_emergency_handoff.sql"
SEALS = ("page.sent", "page.acknowledged", "page.stale_escalated")


def _as_0127_wrote_it() -> str:
    text, end = FIRST.read_text(encoding="utf-8"), "\nEND $$;\n"
    start = text.index("CREATE FUNCTION spine.eh_staging_guard(")
    return text[start:text.index(end, start) + len(end)].replace(
        "CREATE FUNCTION", "CREATE OR REPLACE FUNCTION", 1)


class WritingDownAnEmergencyPageAsksItsOwnCard(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")
        cls.handoff = importlib.import_module("packages.spine.triage.handoff")

    def setUp(self):
        handoff_isolated_store_fixture(self)
        self.texts = 0
        self.shipped = self.conn.execute(
            "SELECT pg_get_functiondef('spine.eh_staging_guard()'::regprocedure)").fetchone()[0]
        self.addCleanup(self._define, self.shipped)

    # ── the campus ────────────────────────────────────────────────────────

    def _define(self, guard):
        with psycopg.connect(db_util.DSN, autocommit=True) as owner:
            owner.execute(guard)

    def _app(self, tenant=None):
        """A new session as the worker's role; a new one for each count, so no
        plan is carried over from a shorter history."""
        conn = psycopg.connect(APP_DSN, autocommit=True)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                     (tenant or db_util.TENANT,))
        self.assertEqual(conn.execute(
            "SELECT current_user::text, rolsuper OR rolbypassrls FROM pg_roles "
            "WHERE rolname = current_user").fetchone(), ("spine_app", False))
        return conn

    def _oncall(self):
        self.conn.execute("INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                          "VALUES (%s, %s) ON CONFLICT DO NOTHING", (db_util.TENANT, ONCALL))

    def _text(self) -> str:
        """An emergency by text message: no page shows help lines, so the
        hand-off owes the on-call a page at once. Returns its card."""
        n, self.texts = self.texts, self.texts + 1
        before = self._cards()
        r = self.client.post("/webhooks/sms/inbound", json={
            "from_number": f"+1{201 + n // 100}55501{n % 100:02d}", "body": WORDS})
        self.assertEqual(r.status_code, 200, r.text)
        new = self._cards() - before
        self.assertEqual(len(new), 1, "FIXTURE: one text, one new emergency card")
        return new.pop()

    def _cards(self) -> set:
        return {str(r[0]) for r in self.conn.execute(
            "SELECT card_id FROM spine.cards WHERE tenant_id = %s AND overlay = 'engaged'",
            (db_util.TENANT,)).fetchall()}

    def _sweep(self, conn):
        return self.handoff.sweep(conn, tenant_id=db_util.TENANT, fake=None,
                                  claimant="fictional-page-guard")

    def _paged(self) -> tuple[str, str, str]:
        """(card, episode, page) of one texted emergency the organ paged."""
        card = self._text()
        out = self._sweep(self._app())
        self.assertEqual((out["pages"]["sent"], out["failures"]), (1, []), out)
        episode, page = self.conn.execute(
            "SELECT episode_id::text, page_id::text FROM spine.emergency_handoffs "
            "WHERE tenant_id = %s AND card_id = %s", (db_util.TENANT, card)).fetchone()
        return card, episode, page

    def _history(self, *, pages: int, emergencies: int):
        """Fill the campus up to that many ordinary pages and emergencies."""
        have = self.conn.execute(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s AND literal "
            "= ANY(%s) AND payload->>'subject_kind' = 'escalation_task'",
            (db_util.TENANT, list(SEALS))).fetchone()[0]
        with self.conn.cursor() as cur:
            cur.executemany(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, %s, %s)",
                [(db_util.TENANT, str(uuid4()), literal, json.dumps(
                    {"page_id": str(uuid4()), "subject_kind": "escalation_task",
                     "subject_id": str(uuid4())}))
                 for _ in range(pages - have // len(SEALS)) for literal in SEALS])
        while self.conn.execute(
                "SELECT count(*) FROM spine.emergency_handoffs WHERE tenant_id = %s",
                (db_util.TENANT,)).fetchone()[0] < emergencies:
            self._paged()
        self.conn.execute("ANALYZE")

    # ── counting ──────────────────────────────────────────────────────────

    def _rows_read(self, act) -> dict:
        """{table: rows its scans visited} of the two tables the guard asks,
        for `act` in a new session, its inserts and all their guards; the
        checks 0127 defers to the commit are not in it. Sequential scans are
        discouraged because a fixture's tables of a dozen rows are read whole
        whatever is asked; with no index to answer, they happen all the same."""
        seen = ("SELECT relname, coalesce(seq_tup_read, 0) + coalesce(idx_tup_fetch, 0) "
                "FROM pg_stat_xact_user_tables WHERE schemaname = 'spine' "
                "AND relname IN ('event_staging', 'pages')")
        conn = self._app()
        with conn.transaction():
            conn.execute("SET LOCAL enable_seqscan = off")
            before = dict(conn.execute(seen).fetchall())
            act(conn)
            after = dict(conn.execute(seen).fetchall())
        return {t: n - before.get(t, 0) for t, n in after.items()}

    def _one_new_emergency(self) -> dict:
        """{act: rows read by table}: found, paged, and answered."""
        card, out, pages = self._text(), {"discovered": 0}, {"sent": 0}
        ack = self.conn.execute(
            "SELECT (value->>'minutes')::int FROM spine.send_policy WHERE policy_key = "
            "'oncall_page_ack' ORDER BY version DESC LIMIT 1").fetchone()[0]
        t, read = db_util.TENANT, {}
        read["found"] = self._rows_read(lambda c: self.handoff._discover(c, t, card, out))
        episode = self.conn.execute(
            "SELECT episode_id::text FROM spine.emergency_handoffs WHERE tenant_id = %s "
            "AND card_id = %s", (t, card)).fetchone()[0]
        read["paged"] = self._rows_read(lambda c: self.handoff._page_owed(
            c, t, episode, (ONCALL, "seam"), ack, pages))
        self.assertEqual((out["discovered"], pages["sent"]), (1, 1))
        page = self.conn.execute(
            "SELECT page_id::text FROM spine.pages WHERE tenant_id = %s AND subject_id = %s",
            (t, episode)).fetchone()[0]
        from packages.spine.paging import acknowledge_page
        read["answered"] = self._rows_read(lambda c: acknowledge_page(
            c, tenant_id=t, page_id=page, actor_ref="dean-rivera"))
        return read

    def test_1_the_rows_read_for_one_emergency_do_not_grow_with_the_campus(self):
        self._oncall()
        seen = {}
        # Fewer than twenty emergencies in all: the intake queues what is above
        # that in one minute (`intake/damper.py`, ADMISSION).
        for name, pages, emergencies in (("short", 150, 3), ("four times as long", 600, 12)):
            self._history(pages=pages, emergencies=emergencies)
            seen[name] = self._one_new_emergency()
            self._define(_as_0127_wrote_it())
            seen[name + ", 0127"] = self._one_new_emergency()
            self._define(self.shipped)
        short, long = seen["short"], seen["four times as long"]
        self.assertEqual(long, short,
                         "the rows read for one new emergency grew with the campus's history")
        # The other half: the same count does see what 0127's own text reads.
        for act, extra in (("found", 8), ("paged", 450), ("answered", 450)):
            with self.subTest(act=act):
                grew = (sum(seen["four times as long, 0127"][act].values())
                        - sum(seen["short, 0127"][act].values()))
                self.assertGreaterEqual(grew, extra, seen)

    # ── refusals ──────────────────────────────────────────────────────────

    def _facts(self, card, literal) -> list:
        return [r[0] for r in self.conn.execute(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
            "AND literal = %s ORDER BY staging_seq", (db_util.TENANT, card, literal)).fetchall()]

    def _answer(self, conn, tenant, card, literal, payload) -> str:
        """What the store says to one staged row, which is never kept."""
        try:
            with conn.transaction(force_rollback=True):
                conn.execute("INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
                             "payload) VALUES (%s, %s, %s, %s)",
                             (tenant, card, literal, json.dumps(payload)))
                conn.execute("SET CONSTRAINTS ALL IMMEDIATE")
        except psycopg.Error as exc:
            return exc.diag.constraint_name or exc.sqlstate
        return "admitted"

    def test_2_every_fact_0127_refuses_is_still_refused(self):
        from packages.spine.paging import acknowledge_page
        self._oncall()
        home = db_util.TENANT
        (late, late_ep, late_page), (told, _, told_page) = self._paged(), self._paged()
        db_util.step_clock(31 * 60, self.conn)
        self.addCleanup(db_util.reset_clock, self.conn)
        pages = {"stale": 0}
        self.handoff._page_stale(self._app(), home, late_page, late_ep, pages)
        self.assertEqual(pages["stale"], 1)
        acknowledge_page(self._app(), tenant_id=home, page_id=told_page, actor_ref="dean-rivera")
        only, _, only_page = self._paged()
        owner = {"page.sent": only, "page.acknowledged": told, "page.stale_escalated": late}
        campus = self._second_tenant()
        with cutc_on(self, campus):
            self._oncall()
            there, _, there_page = self._paged()
            theirs = self._facts(there, "page.sent")[0]

        cases, want = {}, {}

        def case(name, card, literal, payload, expect, *, tenant=home, session=home):
            cases[name], want[name] = (session, tenant, card, literal, payload), expect

        for literal, card in owner.items():
            fact = self._facts(card, literal)
            self.assertEqual(len(fact), 1, (literal, "FIXTURE: each seal was staged once"))
            fact, page = fact[0], fact[0]["page_id"]
            no = "eh_page_binding"
            case(f"{literal}, a second time", card, literal, fact, no)
            case(f"{literal}, a second time, no card", None, literal, fact, no)
            case(f"{literal}, a second time, no card, a scope", None, literal,
                 {**fact, "scope": "system"}, no)
            for other in {only, told, late} - {card}:
                case(f"{literal}, a second time, emergency card {other}", other, literal, fact, no)
            case(f"{literal}, a second time, unknown card", str(uuid4()), literal, fact, no)
            for what, spelt in {"capitals": page.upper(), "a new line": page + "\n",
                                "braces": "{" + page + "}", "no dashes": page.replace("-", ""),
                                "no id at all": "a page", "a number": 7, "null": None,
                                "empty": "", "unknown": str(uuid4())}.items():
                case(f"{literal}, page id: {what}", card, literal, {**fact, "page_id": spelt}, no)
            case(f"{literal}, page id left out", card, literal,
                 {k: v for k, v in fact.items() if k != "page_id"}, no)
            case(f"{literal}, another human or job", card, literal,
                 {**fact, "_actor": {"type": "human", "ref": "ops-lead"}}, no)
            case(f"{literal}, another campus's page here", card, literal,
                 {**fact, "page_id": there_page}, no)
            case(f"{literal}, from another campus's session", card, literal, fact, no,
                 tenant=campus, session=campus)
        case("page.sent, their whole fact here", there, "page.sent", theirs, "eh_page_binding")
        case("page.sent, their fact a second time there", there, "page.sent", theirs,
             "eh_page_binding", tenant=campus, session=campus)
        case("page.sent, written across campuses", there, "page.sent", theirs,
             "eh_tenant_context", tenant=campus)
        for literal in ("page.acknowledged", "page.stale_escalated"):
            case(f"{literal}, a page still open", only, literal,
                 {**self._facts(owner[literal], literal)[0], "page_id": only_page},
                 "eh_page_binding")
        for word in ("backup", "someone"):
            case(f"stale, sealed again with the cascade {word}", late, "page.stale_escalated",
                 {**self._facts(late, "page.stale_escalated")[0], "cascade": word},
                 "eh_page_binding")
        ordinary = {"page_id": only_page, "subject_kind": "escalation_task",
                    "subject_id": str(uuid4())}
        case("an ordinary page's fact", only, "page.sent", ordinary, "admitted")
        case("an ordinary page's fact, no card", None, "page.sent", ordinary, "admitted")
        step = self._facts(only, "redirect.handoff_progress")
        self.assertTrue(step)
        no = "eh_progress_binding"
        case("a step, a second time", only, "redirect.handoff_progress", step[0], no)
        case("a step, on another emergency's card", told, "redirect.handoff_progress", step[0], no)
        case("a step, no card", None, "redirect.handoff_progress", step[0], no)
        for what, change in {"the next revision": {"revision": len(step) + 1},
                             "an unknown episode": {"episode_id": str(uuid4())},
                             "no episode id": {"episode_id": "an episode"},
                             "another episode": {"episode_id": late_ep}}.items():
            case(f"a step, {what}", only, "redirect.handoff_progress", {**step[0], **change}, no)
        case("a contact nobody made", only, "redirect.contact_attempted",
             {"schema": "emergency-handoff/v1", "variant": "governed_staff_fake",
              "attempt_id": str(uuid4())}, "eh_contact_binding")

        def answers():
            sessions = {t: self._app(t) for t in (home, campus)}
            return {name: self._answer(sessions[s], *row) for name, (s, *row) in cases.items()}

        self.assertEqual(answers(), want)
        self._define(_as_0127_wrote_it())
        self.assertEqual(answers(), want, "0127's own text answers one of the cases differently")

    def _second_tenant(self):
        from packages.spine.tests.governed_handoff_common import CutBHelpers
        return CutBHelpers._second_tenant(self)

    # ── two at once ───────────────────────────────────────────────────────

    def test_3_two_workers_at_once_stage_each_fact_once(self):
        """A page and its seal commit together, so a second writer either does
        not see the page yet or sees its seal as well: both are refused. Two
        whole organs beside each other then leave one page and one fact."""
        self._oncall()
        card, _, page = self._paged()
        from packages.spine.paging import acknowledge_page
        one, two = self._app(), self._app()
        with one.transaction():
            acknowledge_page(one, tenant_id=db_util.TENANT, page_id=page, actor_ref="dean-rivera")
            answer = one.execute(
                "SELECT payload FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
                "AND literal = 'page.acknowledged'", (db_util.TENANT, card)).fetchone()[0]
            self.assertEqual(self._answer(two, db_util.TENANT, card, "page.acknowledged", answer),
                             "eh_page_binding", "before the first answer is committed")
        self.assertEqual(self._answer(two, db_util.TENANT, card, "page.acknowledged", answer),
                         "eh_page_binding", "after it")

        cards = [self._text() for _ in range(3)]
        start, outs = threading.Barrier(2), []

        def worker(conn):
            start.wait(30)
            outs.append(self._sweep(conn))

        both = [threading.Thread(target=worker, args=(c,)) for c in (self._app(), self._app())]
        for t in both:
            t.start()
        for t in both:
            t.join(120)
        self.assertEqual(len(outs), 2, "a worker did not come back")
        outs.append(self._sweep(self._app()))          # what lost a lock is taken now
        self.assertEqual([o["failures"] for o in outs], [[], [], []])
        self.assertEqual(sum(o["pages"]["sent"] for o in outs), len(cards), outs)
        for c in cards:
            self.assertEqual(len(self._facts(c, "page.sent")), 1)


if __name__ == "__main__":
    unittest.main()
