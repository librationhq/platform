"""The retention screen reads its clocks 100 at a time: `GET /api/console/retention?clocks_after=`.

Until now one look read every clock of the campus, and the access record of the look
answered 500 from 2,044 clocks on, with legal holds and proposals in the same answer.

No database: the real route, the real `retention` reads and the real `access.seal` run
against a stand-in that answers their SQL from lists. `test_retention_clock_pages_pg`
asks the same through real SQL and row security.

Fictional data only (`example.edu`, `555-01xx`).
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import json
import os
import pathlib
import sys
import unittest
from unittest import mock
from urllib.parse import quote
import uuid
from zoneinfo import ZoneInfo

from fastapi.testclient import TestClient
import psycopg

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import retention  # noqa: E402
from packages.spine.api import app as app_mod  # noqa: E402
from packages.spine.api import retention_api  # noqa: E402
from packages.spine.api import session as session_mod  # noqa: E402
from packages.spine.tenancy import TenancyContextError  # noqa: E402

T1 = "00000000-0000-4000-8000-000000000001"
OP_DEAN = "00000000-0000-4000-8000-0000000000a1"
OP_SHIELD = "00000000-0000-4000-8000-0000000000a2"
HOLD_CARD = "00000000-0000-4000-8000-000000000601"
T0 = datetime(2026, 12, 20, 12, 0, 0, tzinfo=timezone.utc)
#: 01:30 in New York, in the hour that the end of summer time repeats.
TWICE = datetime(2027, 11, 7, 5, 30, tzinfo=timezone.utc)
URL = "/api/console/retention"
OLD_KEYS = {
    "active_policy", "policy_history", "pending_proposals", "legal_holds", "clocks",
    "can_manage_policy", "can_manage_holds", "can_manage_person_holds",
}


def _id(kind: int, n: int) -> str:
    """A fixed id whose order says nothing about `n`, as a random one would not."""
    return str(uuid.UUID(int=uuid.uuid5(uuid.NAMESPACE_OID, f"{kind}:{n}").int))


class _Clock:
    def __init__(self, n: int, expires_at: datetime, *, hidden=False, paused=False):
        self.clock_id, self.card_id, self.report_id = _id(1, n), _id(2, n), _id(3, n)
        self.expires_at, self.hidden, self.paused = expires_at, hidden, paused

    def row(self, zone):
        return (
            self.clock_id, f"report:{self.report_id}", "report_content", "meridian-30d-v1",
            self.expires_at.astimezone(zone), "paused" if self.paused else "running",
        )


class _Campus:
    """The rows one campus holds, answered to the SQL the reads send."""

    isolation_level = None
    closed = False
    broken = False
    #: The time zone of the session: the driver gives each expiry in it.
    zone = timezone.utc

    def __init__(self, clocks):
        self.clocks = list(clocks)
        self.staged: list[dict] = []
        self.asked: list[str] = []
        self.locked: dict[str, set[str]] = {"cards": set(), "reports": set()}
        self.elevated_meanwhile: list[_Clock] = []
        self.clock_error: BaseException | None = None

    @contextmanager
    def transaction(self):
        held = {table: set(ids) for table, ids in self.locked.items()}
        try:
            yield self
        except psycopg.Rollback:
            self.locked = held

    def cursor(self):
        return _Cursor(self)

    def answer(self, sql: str, params):
        self.asked.append(sql)
        if sql == "SHOW transaction_isolation":
            return [("read committed",)]
        if "spine.current_tenant()" in sql:
            return [(T1,)]
        if "FROM spine.operators o " in sql and "FOR SHARE" in sql:
            return [(True, OP_DEAN)]
        if "current_setting('app.reader_seat'" in sql:
            return [("", "", "", "")]
        if "FROM spine.operator_roles r" in sql:
            return [(OP_SHIELD, "shield-officer")]
        if "FROM spine.legal_holds" in sql:
            return [(_id(9, 1), {"kind": "card", "card_id": HOLD_CARD}, "shield-officer", T0, None)]
        if "FROM spine.retention_clocks" in sql:
            if self.clock_error is not None:
                raise self.clock_error
            return [c.row(self.zone) for c in sorted(self.clocks, key=lambda c: (c.expires_at, c.clock_id))]
        if sql.startswith("SELECT 1 FROM spine.") and sql.endswith("FOR SHARE"):
            self.locked["cards" if "spine.cards" in sql else "reports"] |= set(params[1])
            for c in self.elevated_meanwhile:
                c.hidden = c.hidden or c.card_id in params[1]
            return [(1,) for _ in params[1]]
        if "SELECT report_id, card_id FROM spine.reports" in sql:
            return [(c.report_id, c.card_id) for c in self.clocks if c.report_id in set(params[1])]
        if "implicated_refs" in sql:
            asked = set(params[1])
            return [(c.card_id, ["dean-rivera"]) for c in self.clocks if c.hidden and c.card_id in asked]
        if "SELECT operator_id, handle FROM spine.operators" in sql:
            return [(OP_DEAN, "dean-rivera"), (OP_SHIELD, "shield-officer")]
        if "FROM spine.retention_pauses" in sql:
            asked = set(params[1])
            return [(_id(4, i), c.clock_id, "hold", T0) for i, c in enumerate(self.clocks)
                    if c.paused and c.clock_id in asked]
        if "INSERT INTO spine.event_staging" in sql:
            self.staged.append(json.loads(params[3]))
        return []


class _Cursor:
    def __init__(self, campus):
        self.campus, self.rows = campus, []

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql, params=None):
        self.rows = list(self.campus.answer(sql, params))

    def fetchone(self):
        return self.rows.pop(0) if self.rows else None

    def fetchall(self):
        rows, self.rows = self.rows, []
        return rows


def _spread(n: int) -> list[_Clock]:
    """`n` clocks, seven to one expiry, so that a page ends between equal expiries."""
    return [_Clock(i, T0 + timedelta(hours=i // 7)) for i in range(n)]


class RetentionClockPagesTest(unittest.TestCase):
    def setUp(self):
        env = mock.patch.dict(os.environ, {
            "SPINE_TENANT_ID": T1,
            "SPINE_DATABASE_URL": "postgresql://fictional/db",
            "SPINE_SESSION_SECRET": "fictional-test-secret",
        })
        env.start()
        self.addCleanup(env.stop)
        self.campus = _Campus([])

        @contextmanager
        def conn():
            yield self.campus

        for patch in (
            mock.patch.object(retention_api, "_conn", conn),
            mock.patch.object(retention, "holds_role", return_value=True),
        ):
            patch.start()
            self.addCleanup(patch.stop)
        app_mod.app.dependency_overrides[session_mod.require_operator] = (
            lambda: session_mod.WitnessedOperator(
                operator_id=OP_DEAN, handle="dean-rivera", display_name="Dean Rivera",
                tenant_id=T1, campus="Meridian Ridge University (synthetic)",
            )
        )
        self.addCleanup(app_mod.app.dependency_overrides.clear)
        self.client = TestClient(app_mod.app, raise_server_exceptions=False)

    def _page(self, after: str = "", **more: str) -> dict:
        query = "&".join(f"{k}={quote(v, safe='')}" for k, v in {"clocks_after": after, **more}.items())
        r = self.client.get(f"{URL}?{query}")
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def _walk(self, between=lambda n: None) -> list[dict]:
        pages, after = [], ""
        while True:
            pages.append(self._page(after))
            after = pages[-1]["clocks_page"]["next_after"]
            if after is None:
                return pages
            self.assertLess(len(pages), 200, "the walk does not end")
            between(len(pages))

    def _in_order(self) -> list[str]:
        seen = [c for c in self.campus.clocks if not c.hidden]
        return [c.clock_id for c in sorted(seen, key=lambda c: (c.expires_at, c.clock_id))]

    def test_a_campus_past_the_size_of_one_access_record_is_still_read(self):
        for n in (2_043, 2_044, 5_000):
            with self.subTest(clocks=n):
                self.campus = _Campus(_spread(n))
                body = self._page()
                self.assertEqual(len(body["clocks"]), 100)
                self.assertEqual(body["clocks_page"]["total"], n)
                self.assertEqual(len(body["legal_holds"]), 1)

    def test_every_clock_is_on_exactly_one_page_in_the_order_of_the_whole_list(self):
        for clocks in (_spread(1), _spread(100), _spread(101), _spread(730),
                       [_Clock(i, T0) for i in range(350)],
                       [_Clock(i, T0 + timedelta(microseconds=i // 3)) for i in range(350)]):
            with self.subTest(clocks=len(clocks)):
                self.campus = _Campus(clocks)
                pages = self._walk()
                walked = [c["clock_id"] for p in pages for c in p["clocks"]]
                self.assertEqual(walked, self._in_order())
                self.assertEqual(len(pages), -(-len(clocks) // 100), "no page is empty")
                before = 0
                for p in pages:
                    self.assertEqual(p["clocks_page"]["before"], before)
                    self.assertEqual(p["clocks_page"]["total"], len(clocks))
                    before += len(p["clocks"])

    def test_the_access_record_of_a_page_holds_what_that_page_showed(self):
        self.campus = _Campus(_spread(250))
        far = self._in_order()[240]
        for page in self._walk() + [self._page(keep_clock=far)]:
            sealed = self.campus.staged.pop(0)
            shown = page["clocks"] + [c for c in [page["clocks_page"]["kept"]] if c]
            self.assertEqual(sealed["subjects"]["report"], sorted(c["report_id"] for c in shown))
            self.assertEqual(sealed["subjects"]["card"],
                             sorted([HOLD_CARD, *(c["card_id"] for c in shown)]))
        self.assertEqual(len(shown), 101)

    def test_a_seat_reads_the_same_bytes_whether_or_not_hidden_clocks_exist(self):
        """W6-3: no total, no position, no short page and no cursor tells of a hidden clock."""
        clocks = _spread(420)
        for c in clocks[50:130] + clocks[::9]:
            c.hidden = True
        hidden = next(c for c in clocks if c.hidden)
        for keep in ({}, {"keep_clock": hidden.clock_id}):
            answers = []
            for world in (clocks, [c for c in clocks if not c.hidden]):
                self.campus, after, pages = _Campus(world), "", []
                while after is not None:
                    pages.append(self._page(after, **keep))
                    after = pages[-1]["clocks_page"]["next_after"]
                answers.append(pages)
            self.assertEqual(answers[0], answers[1])
        self.assertEqual({len(p["clocks"]) for p in answers[0][:-1]}, {100})
        self.assertNotIn(hidden.clock_id, json.dumps(answers))

    def test_a_place_that_names_a_hidden_clock_is_answered_as_if_there_were_none(self):
        """W6-3: a cursor can be typed in. The next clock the seat may see comes first, also when it shares its
        instant with the hidden one, in whatever time zone the session is."""
        clocks = [_Clock(i, TWICE + timedelta(microseconds=i // 7), hidden=i % 3 == 0) for i in range(350)]
        seen = sorted((c.expires_at, c.clock_id) for c in clocks if not c.hidden)
        for zone in ("UTC", "America/New_York"):
            for named in [c for c in clocks if c.hidden][::9]:
                place, answers = (named.expires_at, named.clock_id), []
                for world in (clocks, [c for c in clocks if not c.hidden]):
                    self.campus = _Campus(world)
                    self.campus.zone = ZoneInfo(zone)
                    answers.append(self._page(retention.clock_page_cursor(*place), keep_clock=named.clock_id))
                with self.subTest(zone=zone, clock=named.clock_id):
                    self.assertEqual(answers[0], answers[1])
                    self.assertEqual([c["clock_id"] for c in answers[0]["clocks"]],
                                     [i for at, i in seen if (at, i) > place][:100])

    def test_clocks_of_one_instant_in_an_hour_that_comes_twice_are_all_shown(self):
        """Python calls no time in such an hour equal to the same instant in another zone: when a page ended
        between two clocks of one instant, the second was on no page, and the total still counted it."""
        two = [_Clock(i, TWICE + timedelta(microseconds=min(i, 99))) for i in range(101)]
        one_instant = [_Clock(i, TWICE) for i in range(210)]
        both_times = [_Clock(i, TWICE + timedelta(hours=i % 2, microseconds=i // 6)) for i in range(350)]
        for zone in ("UTC", "Asia/Kolkata", "America/New_York"):
            for clocks in (two, one_instant, both_times):
                with self.subTest(zone=zone, clocks=len(clocks)):
                    self.campus = _Campus(clocks)
                    self.campus.zone = ZoneInfo(zone)
                    pages = self._walk()
                    self.assertEqual([c["clock_id"] for p in pages for c in p["clocks"]], self._in_order())
                    self.assertEqual({p["clocks_page"]["total"] for p in pages}, {len(clocks)})

    def test_a_clock_that_moves_or_starts_between_two_pages_loses_no_other(self):
        self.campus = _Campus(_spread(300))
        before = self._in_order()
        by_id = {c.clock_id: c for c in self.campus.clocks}
        shown_already, not_yet = by_id[before[40]], by_id[before[99]]
        later = by_id[before[150]]

        def between(n):
            if n == 1:
                # A resume moves an expiry later, never earlier.
                shown_already.expires_at += timedelta(hours=30)
                not_yet.expires_at += timedelta(seconds=1)
                later.expires_at += timedelta(days=400)
                self.campus.clocks.append(_Clock(9_000, T0 + timedelta(days=500)))

        walked = [c["clock_id"] for p in self._walk(between) for c in p["clocks"]]
        self.assertEqual(set(walked), set(before) | {_id(1, 9_000)})
        twice = {i for i in walked if walked.count(i) > 1}
        self.assertEqual(twice, {shown_already.clock_id, not_yet.clock_id})

    def test_a_page_locks_the_cards_it_shows_and_no_other(self):
        """A share lock stops the routing of its card: a look must not put one on every card of the campus."""
        self.campus = _Campus(_spread(350))
        page = self._page(keep_clock=self._in_order()[340])
        shown = {c["card_id"] for c in [*page["clocks"], page["clocks_page"]["kept"]]}
        self.assertEqual(len(shown), 101)
        for table in ("cards", "reports"):
            self.assertEqual(self.campus.locked[table], shown | {HOLD_CARD})

    def test_a_card_elevated_while_the_page_is_read_is_not_shown_and_leaves_no_gap(self):
        """W6-3: the page is judged again under its locks. The second card comes onto the page
        only because the first one left it, and is judged too."""
        self.campus = _Campus(_spread(250))
        order = self._in_order()
        self.campus.elevated_meanwhile = [c for c in self.campus.clocks if c.clock_id in (order[5], order[100])]
        page = self._page()
        rest = [i for i in order if i not in (order[5], order[100])]
        self.assertEqual([c["clock_id"] for c in page["clocks"]], rest[:100])
        self.assertEqual((page["clocks_page"]["before"], page["clocks_page"]["total"]), (0, 248))
        shown = sorted([HOLD_CARD, *(c["card_id"] for c in page["clocks"])])
        self.assertEqual(self.campus.staged[0]["subjects"]["card"], shown)
        self.assertEqual(sorted(self.campus.locked["cards"]), shown, "a cut that was given up keeps no lock")
        self.assertEqual(self._page(page["clocks_page"]["next_after"])["clocks"][0]["clock_id"], rest[100])

    def test_the_clock_a_seat_acted_on_comes_with_the_page_it_left(self):
        self.campus = _Campus(_spread(300))
        order = self._in_order()
        moved = next(c for c in self.campus.clocks if c.clock_id == order[120])
        second = self._page()["clocks_page"]["next_after"]
        self.assertIsNone(self._page(second, keep_clock=moved.clock_id)["clocks_page"]["kept"],
                          "a clock on the page is not shown twice")
        moved.expires_at += timedelta(days=400)
        page = self._page(second, keep_clock=moved.clock_id)
        self.assertEqual(page["clocks_page"]["kept"]["clock_id"], moved.clock_id)
        self.assertEqual([c["clock_id"] for c in page["clocks"]], self._in_order()[100:200])
        self.assertIsNone(self._page(keep_clock=_id(1, 77_777))["clocks_page"]["kept"])

    def test_clocks_that_cannot_be_read_leave_the_holds_on_the_screen_and_say_so(self):
        self.campus = _Campus(_spread(5))
        self.campus.clock_error = psycopg.errors.QueryCanceled("fictional")
        with self.assertLogs(retention_api.__name__, "ERROR"):
            body = self._page()
        self.assertEqual(len(body["legal_holds"]), 1)
        self.assertEqual(body["clocks"], [])
        self.assertEqual(body["clocks_page"], {
            "readable": False, "total": None, "before": None, "next_after": None, "kept": None})
        self.assertEqual(self.campus.staged[0]["subjects"], {"card": [HOLD_CARD]})

    def test_a_refused_campus_a_lost_seat_or_a_dead_connection_is_never_read_as_missing_clocks(self):
        for error in (TenancyContextError("fictional"), PermissionError("fictional"),
                      psycopg.InterfaceError("fictional")):
            with self.subTest(error=type(error).__name__):
                self.campus = _Campus(_spread(5))
                self.campus.clock_error = error
                r = self.client.get(f"{URL}?clocks_after=")
                self.assertGreaterEqual(r.status_code, 400)
                self.assertEqual(self.campus.staged, [])

    def test_a_request_that_names_no_page_gets_every_clock_and_no_new_field(self):
        """A tab opened before the deploy: it cannot say that clocks are missing."""
        self.campus = _Campus(_spread(250))
        r = self.client.get(URL)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(set(r.json()), OLD_KEYS)
        self.assertEqual([c["clock_id"] for c in r.json()["clocks"]], self._in_order())
        self.campus.clock_error = psycopg.errors.QueryCanceled("fictional")
        self.assertEqual(self.client.get(URL).status_code, 500)

    def test_the_card_filter_is_cut_and_counted_like_the_rest(self):
        self.campus = _Campus(_spread(250))
        one = self.campus.clocks[200]
        body = self._page(card_id=one.card_id)
        self.assertEqual([c["clock_id"] for c in body["clocks"]], [one.clock_id])
        self.assertEqual(body["clocks_page"]["total"], 1)

    def test_a_cursor_that_is_none_is_refused_before_any_clock_is_read(self):
        self.campus = _Campus(_spread(150))
        good = self._page()["clocks_page"]["next_after"]
        stamp, clock = good.split("_")
        self.campus.asked.clear()
        for bad in ("x", " ", good + " ", good + "\n", clock, stamp, f"{stamp}_{clock.upper()}",
                    f"2026-13-01T00:00:00.000000Z_{clock}", f"0000-01-01T00:00:00.000000Z_{clock}",
                    f"{stamp[:-1]}+05:30_{clock}", f"{stamp}_urn:uuid:{clock}", "\x00", "é" * 40):
            with self.subTest(cursor=bad):
                r = self.client.get(f"{URL}?clocks_after={quote(bad, safe='')}")
                self.assertEqual(r.status_code, 422, r.text)
                self.assertEqual(r.json(), {"detail": "clocks_after must be the next_after of a page of clocks"})
        r = self.client.get(f"{URL}?clocks_after=&keep_clock=x")
        self.assertEqual((r.status_code, r.json()["detail"]),
                         (422, "keep_clock must be a canonical lowercase UUID"))
        self.assertFalse([q for q in self.campus.asked if "retention_clocks" in q])

    def test_who_paused_is_asked_for_the_clocks_of_the_page_only(self):
        self.campus = _Campus([_Clock(i, T0, paused=True) for i in range(300)])
        body = self._page()
        self.assertTrue(all(len(c["open_pauses"]) == 1 for c in body["clocks"]))
        self.assertEqual(sum("retention.clock_paused" in q for q in self.campus.asked), 100)


if __name__ == "__main__":
    unittest.main()
