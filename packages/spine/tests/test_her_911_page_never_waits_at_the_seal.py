"""Issue 690, its next change: her 911 page through the form on her receipt
page never waits for her card's holder at the deflection's seal.

A member whose report is already held as an emergency sends her alarm again
through the form on her receipt page (`POST /r/{receipt}`). Her contest folds
and commits without her card's lock (pull request 1350). The door then seals
the 911 page it is about to send (`api/app.py`, `_seal_deflection`), and
before this change it asked for her card's row FOR UPDATE with no bound
first, so whoever held that row (the handoff sweep, across its call to the
provider) decided when she read her 911 line.

What these tests hold:

  * one judgment, in `_seal_deflection`, for both its callers: one statement
    with no lock reads the report's channel, its card's overlay and whether a
    seal is staged on the card; where nothing is left to write (a
    `member_web` report, a seal staged, a live overlay the seal cannot
    advance) the answer is `already_sealed` without asking for any row.
    Everything else takes the locked path, writing what it wrote before: a
    table over every value of the statespec's `Overlay` (imported), a seal
    staged or not, and every channel `reports_source_channel_check` admits
    (read from `pg_constraint`), driven through the member page's own route
    while a second session holds her card's row;
  * the member page's route keeps its wait otherwise (the orchestrator's
    decision 3), its answers and refusals whole;
  * the form asks for her card's row without waiting; where another session
    holds it, her page is sent at once and the seal is written right after
    it, in her request's own after-response work, on its own connection,
    in a transaction that begins as soon as her page is sent and waits for
    the row inside it (decisions 1 and 2): her page's bytes reach a client
    of a real loopback server while the row is held; the seal's staged
    moment is no later than the holder's reading of the database's clock
    before it lets go; one seal per card, the refusals and faults said in
    the same lines as before, nothing of her words or her receipt in any
    line;
  * the receiving side: the doors as the application's own login
    (`spine_app`), the worker's own beat, the governed handoff's episode,
    and one page at the fictional pager once its deadline has passed on the
    database's clock.

Entries are public: `POST /api/reports`, `POST /r/{receipt}` (as a browser
posts the form, to a uvicorn server on a loopback port), `GET /r/{receipt}`,
`POST /api/reports/{id}/deflection-rendered`, the console's seat routes, and
the worker's beat and the handoff sweep. A race is held open by a session
holding a lock, seen waiting, never by a sleep. Where no route reaches a
state (an overlay set on a fresh card, a seal staged on an engaged card, a
report of another channel, an engagement in flight), a row write builds it
and says FIXTURE. Fictional campus and identities only.
"""
import http.client
import json
import logging
import os
import pathlib
import re
import socket
import sys
import threading
import time
import unittest
import urllib.parse
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.intake import damper  # noqa: E402
from packages.spine.statespec.model import Overlay  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_alarm_never_waits_on_a_card_lock as cure  # noqa: E402
from packages.spine.tests import test_alarm_waiting_holds as waiting  # noqa: E402
from packages.spine.tests import test_repeat_alarm_holds as made  # noqa: E402

BOUND = made.BOUND
SEAT, ONCALL = made.SEAT, made.ONCALL
OTHER = made.OTHER
EP_PAGER = cure.EP_PAGER
#: the product's own loggers (`logging.getLogger(__name__)` under `packages`)
PRODUCT_LOGS = "packages"
APP_LOG = "packages.spine.api.app"
#: the locked path's two refusals, each whole
NOT_THIS_CHANNEL = ("This endpoint cannot confirm a web deflection for this "
                    "report.")
NOT_LIVE = "no live deflection on this card — sealing it would be a false event"
SEALED = {"sealed": True, "already_sealed": False}
ALREADY = {"sealed": True, "already_sealed": True}

#: Each value of the statespec's `Overlay`, decided: what the seal does on a
#: `member_web` report whose card is at it. `advances` (the seal's CAS moves
#: it to `contact_attempted`), `live` (a live hold the seal confirms but
#: cannot advance) or None (no live hold: refused). A value added later fails
#: `test_T1` until its row is decided here.
DECIDED = {Overlay.NONE: None, Overlay.ENGAGED: "advances",
           Overlay.CONTACT_ATTEMPTED: "live", Overlay.HANDOFF_CONFIRMED: None}


def _web_payload(report_id):
    return {"surface": "member_web", "report_ref": str(report_id),
            "_actor": {"type": "system_job", "ref": "member_web_surface"}}


def _until(what, predicate):
    """Until `predicate()` holds; the bound is a failure, never a pass."""
    deadline = time.monotonic() + BOUND
    while time.monotonic() < deadline:
        if predicate():
            return
        time.sleep(0.05)
    raise AssertionError(f"fixture: {what} did not come within {BOUND} s")


class _Captured(logging.Handler):
    """Every record the product's own loggers emit while installed."""

    def __init__(self):
        super().__init__(logging.DEBUG)
        self.records = []

    def emit(self, record):
        self.records.append(record)

    def lines(self, name=APP_LOG):
        return [(r.levelname, r.getMessage()) for r in self.records
                if r.name == name]


class _AfterPage:
    """The product's own `_seal_after_page`, wrapped by name: counts the
    calls her requests' after-response work made, and those that ended.
    Nothing else changes."""

    def __init__(self, real):
        self.real = real
        self.calls = self.ended = 0

    def __call__(self, *args, **kwargs):
        self.calls += 1
        try:
            return self.real(*args, **kwargs)
        finally:
            self.ended += 1


def _serve(cls):
    """The application, served by uvicorn 0.52.0 on a loopback port in this
    process (so a patch of the door's connection reaches it), with no log
    configuration of its own and no access log (an access line would carry
    her receipt in its path)."""
    import uvicorn
    from packages.spine.api.app import app
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(("127.0.0.1", 0))
    sock.listen(64)
    server = uvicorn.Server(uvicorn.Config(
        app, lifespan="off", log_config=None, access_log=False,
        timeout_graceful_shutdown=5))
    thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]},
                              daemon=True)
    thread.start()

    def stop():
        server.should_exit = True
        thread.join(BOUND)
        sock.close()
    cls.addClassCleanup(stop)
    _until("the loopback server", lambda: server.started)
    cls.port = sock.getsockname()[1]
    cls.server = server


class _Browser:
    """One keep-alive connection to the loopback server, as a browser holds
    one: the form's post, and the status read."""

    def __init__(self, case):
        # longer than any join on her answer: a page that never came is
        # read at the test's own assertion, not as the socket's timeout
        self.http = http.client.HTTPConnection("127.0.0.1", case.port,
                                               timeout=2 * BOUND)
        case.addCleanup(self.http.close)

    def _answer(self):
        answer = self.http.getresponse()
        return (answer.status, {k.lower(): v for k, v in answer.getheaders()},
                answer.read().decode("utf-8"))

    def form(self, receipt, words):
        self.http.request("POST", f"/r/{receipt}",
                          body=urllib.parse.urlencode({"why": words}),
                          headers={"Content-Type":
                                   "application/x-www-form-urlencoded"})
        return self._answer()

    def read(self, receipt):
        self.http.request("GET", f"/r/{receipt}")
        return self._answer()


# What the three classes share, borrowed by name into each (as this suite
# borrows #669's helpers): each class that uses them builds its own
# database in its own `setUpClass`.
def _idle(self):
    """Until every request the loopback server took has ended, its
    after-response work included (uvicorn's own task set)."""
    _until("her request's after-response work ending",
           lambda: not self.server.server_state.tasks)


def _session(self, dsn=None):
    conn = psycopg.connect(dsn or db_util.DSN, autocommit=True)
    self.addCleanup(conn.close)
    conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                 (db_util.TENANT,))
    return conn


def _staged(self, card_id):
    """The seal's two literals staged on the card, payloads whole."""
    return [(literal, payload) for literal, payload in self._rows(
        "SELECT literal, payload FROM spine.event_staging WHERE "
        "tenant_id = %s AND card_id = %s AND literal IN "
        "('redirect.deflection_sealed', 'redirect.contact_attempted') "
        "ORDER BY staging_seq", db_util.TENANT, card_id)]


def _seal_moment(self, card_id):
    [(moment,)] = self._rows(
        "SELECT created_at FROM spine.event_staging WHERE tenant_id = %s "
        "AND card_id = %s AND literal = 'redirect.deflection_sealed'",
        db_util.TENANT, card_id)
    return moment


def _app_sessions(self):
    """(sessions of the application's login, of them waiting on a
    lock)."""
    return self.conn.execute(
        "SELECT count(*), count(*) FILTER (WHERE wait_event_type = "
        "'Lock') FROM pg_stat_activity WHERE usename = %s",
        (waiting.APP_LOGIN,)).fetchone()


def _held(self):
    """Her report, and her first alarm through the JSON door, which
    engages her card and seals nothing (her page never confirms): R23's
    state."""
    report, tag = self._report()
    alarm = made._alarm(tag)
    first = self._contest(report["receipt"], alarm)["appeal_id"]
    self.assertEqual(self._card(report["card_id"]),
                     ("engaged", "received"),
                     "fixture: her first alarm did not hold her card")
    self.assertEqual(self._staged(report["card_id"]), [])
    self._burst_live(report["report_id"], alarm)
    return report, alarm, first, tag


def _no_part_of_her(self, captured, report, words, tag):
    """No line of the product's says her words or her receipt, whole or
    in part (any ten characters of the receipt, the words' own tag, or
    the words in another case)."""
    receipt = report["receipt"]
    parts = {receipt[i:i + 10] for i in range(len(receipt) - 9)}
    parts |= {tag, words, words.lower(), words.upper()}
    said = [r.getMessage() + repr(r.args) for r in captured.records]
    leaked = [p for p in parts for line in said if p in line]
    self.assertEqual(leaked, [], "a product line said part of her "
                     "words or her receipt")




def _with_fixtures(cls):
    """The shared reads and acts, set on `cls` by name: #669's helpers and
    the ones above."""
    for name in ("_rows", "_card", "_appeals", "_report", "_contest",
                 "_burst_live", "_sign_in", "_seat", "_close", "_age"):
        setattr(cls, name, getattr(made.RepeatAlarmHolds, name))
    for name in ("_idle", "_session", "_staged", "_seal_moment",
                 "_app_sessions", "_held", "_no_part_of_her"):
        setattr(cls, name, globals()[name])
    return cls


def _start(cls):
    env = mock.patch.dict(os.environ, {
        "SPINE_DATABASE_URL": db_util.DSN,
        "SPINE_TENANT_ID": db_util.TENANT,
        "SPINE_SESSION_SECRET": "test-session-secret",
    })
    env.start()
    cls.addClassCleanup(env.stop)
    waiting._make_app_login(cls)
    cls.client = made._client()
    cls.addClassCleanup(cls.client.close)
    cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
    cls.addClassCleanup(cls.conn.close)
    cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                     (db_util.TENANT,))
    cls.conn.execute(
        "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
        "VALUES (%s, %s)", (db_util.TENANT, ONCALL))


def _as_the_application(case):
    """The doors as `spine_app` for the whole test, the seal after her page
    included; the product's own lines captured; the after-page seal counted."""
    from packages.spine.api import app as app_module
    case.client.cookies.clear()
    case.enterContext(mock.patch.dict(
        damper.ADMISSION, {"unverified_per_window": 500}))
    case.enterContext(mock.patch.object(
        app_module, "_conn", waiting._app_conn(case.app_dsn)))
    # (`create`: on the base, which has no such function, nothing calls it)
    case.after = _AfterPage(getattr(app_module, "_seal_after_page", None))
    case.enterContext(mock.patch.object(app_module, "_seal_after_page",
                                        case.after, create=True))
    case.captured = _Captured()
    product = logging.getLogger(PRODUCT_LOGS)
    level = product.level
    product.addHandler(case.captured)
    product.setLevel(logging.DEBUG)

    def restore():
        product.removeHandler(case.captured)
        product.setLevel(level)
    case.addCleanup(restore)


@_with_fixtures
class TheSealAnswersBeforeAnyLock(unittest.TestCase):
    """The one judgment, through the member page's own route, as the
    application. One class database (`start_db`)."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        _start(cls)

    def setUp(self):
        _as_the_application(self)

    def _channels(self):
        """Every value `reports_source_channel_check` admits, read from the
        database's own declaration, never retyped."""
        [(check,)] = self._rows(
            "SELECT pg_get_constraintdef(oid) FROM pg_constraint WHERE "
            "conname = 'reports_source_channel_check'")
        channels = re.findall(r"'([^']+)'::text", check)
        self.assertIn("member_web", channels, check)
        return channels

    def _state(self, overlay, sealed, channel):
        """FIXTURE: her calm report through the door (a fresh card,
        `none`), then by row writes: the card's overlay, a seal staged with
        the member page's own payload, and the report's channel."""
        report, _ = self._report()
        card = report["card_id"]
        self._rows("UPDATE spine.cards SET overlay = %s WHERE tenant_id = %s "
                   "AND card_id = %s RETURNING card_id", overlay.value,
                   db_util.TENANT, card)
        if sealed:
            self._rows("INSERT INTO spine.event_staging (tenant_id, card_id, "
                       "literal, payload) VALUES (%s, %s, "
                       "'redirect.deflection_sealed', %s) RETURNING card_id",
                       db_util.TENANT, card,
                       json.dumps(_web_payload(report["report_id"])))
        self._rows("UPDATE spine.reports SET source_channel = %s WHERE "
                   "tenant_id = %s AND report_id = %s RETURNING report_id",
                   channel, db_util.TENANT, report["report_id"])
        return report

    def _expected(self, overlay, sealed, channel, report):
        """(waits, status, answer, the card's overlay after, the rows staged
        after), from the decided table, never from the product."""
        payload = _web_payload(report["report_id"])
        before = [("redirect.deflection_sealed", payload)] if sealed else []
        refused = (True, 409)
        if channel != "member_web":
            return (*refused, {"detail": NOT_THIS_CHANNEL}, overlay.value,
                    before)
        decided = DECIDED[overlay]
        if decided is None:
            return (*refused, {"detail": NOT_LIVE}, overlay.value, before)
        seal = [] if sealed else [("redirect.deflection_sealed", payload)]
        if decided == "live":
            if sealed:
                return (False, 200, ALREADY, overlay.value, before)
            return (True, 200, SEALED, overlay.value, before + seal)
        return (True, 200, ALREADY if sealed else SEALED, "contact_attempted",
                before + seal + [("redirect.contact_attempted", payload)])

    def test_T1_one_table_over_every_overlay_seal_and_channel(self):
        """For each value of `Overlay`, a seal staged or not, and each
        channel: a second session holds her card's row FOR UPDATE (the
        handoff sweep's own lock); the member page's route confirms her
        render as the application. The row says whether she was seen waiting
        on the lock, her answer whole, and the card and the seal's rows
        after release. Only `member_web`, a seal staged and
        `contact_attempted` is answered without waiting; everything else
        waits as before and writes or refuses as before.

        A channel `reports_source_channel_check` gains later takes the
        locked path's channel refusal by the product's own rule (only a
        `member_web` report confirms a web deflection), so it is decided by
        that rule here, not by a list typed in this test.
        Red on the base at the `contact_attempted`, sealed, `member_web` row:
        she waits."""
        from packages.spine.api import receipt_door
        from packages.spine.api import app as app_module
        self.assertEqual(set(DECIDED), set(Overlay),
                         "a value of the overlay has no decided row")
        channels = self._channels()
        for overlay in Overlay:
            for sealed in (False, True):
                for channel in channels:
                    with self.subTest(overlay=overlay.value, sealed=sealed,
                                      channel=channel):
                        report = self._state(overlay, sealed, channel)
                        card = report["card_id"]
                        token = receipt_door.token(
                            db_util.TENANT, report["report_id"],
                            domain=app_module._RENDER_DOMAIN)
                        holder, hers = self._session(), made._client()
                        self.addCleanup(hers.close)
                        with holder.transaction():
                            holder.execute(
                                "SELECT 1 FROM spine.cards WHERE tenant_id = "
                                "%s AND card_id = %s FOR UPDATE",
                                (db_util.TENANT, card))
                            th, bh = made._run(lambda: hers.post(
                                f"/api/reports/{report['report_id']}/"
                                "deflection-rendered",
                                json={"render_token": token}))
                            waited = cure._wait_or_done(self.conn, 1, th)
                            stuck = th.is_alive()
                        answer = made._result(self, th, bh)
                        waits, status, body, overlay_after, rows = (
                            self._expected(overlay, sealed, channel, report))
                        self.assertEqual(
                            (waited, stuck, answer.status_code,
                             answer.json()),
                            (waits, waits, status, body))
                        self.assertEqual(self._card(card),
                                         (overlay_after, "received"))
                        self.assertEqual(self._staged(card), rows)
        self.assertEqual(self.captured.lines(), [])

    def test_T2_an_engagement_in_flight_is_waited_for_and_sealed(self):
        """FIXTURE: her calm report's card (`none`) is being engaged by
        another session, uncommitted, holding its row. The lock-free read
        sees `none`; the seal never answers that read's refusal: it waits
        for the row, and once the engagement commits it seals and advances.
        Red when the lock-free read answers a refusal."""
        from packages.spine.api import receipt_door
        from packages.spine.api import app as app_module
        report, _ = self._report()
        card = report["card_id"]
        self.assertEqual(self._card(card), ("none", "received"))
        token = receipt_door.token(db_util.TENANT, report["report_id"],
                                   domain=app_module._RENDER_DOMAIN)
        engaging = self._session()
        with engaging.transaction():
            engaging.execute("UPDATE spine.cards SET overlay = 'engaged' "
                             "WHERE tenant_id = %s AND card_id = %s",
                             (db_util.TENANT, card))
            th, bh = made._run(lambda: self.client.post(
                f"/api/reports/{report['report_id']}/deflection-rendered",
                json={"render_token": token}))
            waited = cure._wait_or_done(self.conn, 1, th)
        answer = made._result(self, th, bh)
        self.assertEqual((waited, answer.status_code, answer.json()),
                         (True, 200, SEALED))
        payload = _web_payload(report["report_id"])
        self.assertEqual(self._card(card), ("contact_attempted", "received"))
        self.assertEqual(self._staged(card), [
            ("redirect.deflection_sealed", payload),
            ("redirect.contact_attempted", payload)])

    def test_T3_another_campus_s_sealed_report_is_unknown_here(self):
        """A report of another fictional campus, its card `contact_attempted`
        with its seal staged (the lock-free state there), confirmed at this
        campus's route with a capability this campus's key signs for its id:
        refused 404 whole, as before, by the door as the application and as
        the owner's login alike; nothing written on either campus. Red when
        the lock-free read drops its campus filter (as the owner)."""
        from packages.spine.api import receipt_door
        from packages.spine.api import app as app_module
        self._rows("INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                   "synthetic) VALUES (%s, 'seal-690-other', "
                   "'Fictional Other Campus', true) ON CONFLICT DO NOTHING "
                   "RETURNING tenant_id", OTHER)
        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": OTHER}):
            theirs, _ = self._report()
        payload = _web_payload(theirs["report_id"])
        there = self._session()
        there.execute("SELECT set_config('app.tenant_id', %s, false)",
                      (OTHER,))
        there.execute("UPDATE spine.cards SET overlay = 'contact_attempted' "
                      "WHERE tenant_id = %s AND card_id = %s",
                      (OTHER, theirs["card_id"]))
        there.execute("INSERT INTO spine.event_staging (tenant_id, card_id, "
                      "literal, payload) VALUES (%s, %s, "
                      "'redirect.deflection_sealed', %s)",
                      (OTHER, theirs["card_id"], json.dumps(payload)))
        counts = ("SELECT tenant_id::text, count(*) FROM spine.event_staging "
                  "WHERE tenant_id IN (%s, %s) GROUP BY 1 ORDER BY 1")
        before = self._rows(counts, db_util.TENANT, OTHER)
        token = receipt_door.token(db_util.TENANT, theirs["report_id"],
                                   domain=app_module._RENDER_DOMAIN)
        owner = mock.patch.object(app_module, "_conn",
                                  waiting._app_conn(db_util.DSN))
        for login in ("application", "owner"):
            with self.subTest(login=login):
                if login == "owner":
                    owner.start()
                    self.addCleanup(owner.stop)
                answer = self.client.post(
                    f"/api/reports/{theirs['report_id']}/deflection-rendered",
                    json={"render_token": token})
                self.assertEqual((answer.status_code, answer.json()),
                                 (404, {"detail": "unknown report"}))
                self.assertEqual(self._rows(counts, db_util.TENANT, OTHER),
                                 before)
                self.assertEqual(
                    there.execute("SELECT overlay FROM spine.cards WHERE "
                                  "tenant_id = %s AND card_id = %s",
                                  (OTHER, theirs["card_id"])).fetchall(),
                    [("contact_attempted",)])


@_with_fixtures
class HerPageThroughTheFormIsSentFirst(unittest.TestCase):
    """The form on her receipt page, served on a loopback port, as the
    application. One class database (`start_db`)."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        _start(cls)
        _serve(cls)

    def setUp(self):
        _as_the_application(self)

    def _page(self, answer):
        """Her page whole: the deflection, today's headers, nothing else."""
        from packages.spine.api import receipt_door
        from packages.spine.api import app as app_module
        status, headers, text = answer
        self.assertEqual((status, text),
                         (200, receipt_door.deflection_page(queued=False)))
        self.assertEqual(
            {k: headers.get(k.lower()) for k in app_module._PAGE_HEADERS},
            dict(app_module._PAGE_HEADERS))
        self.assertEqual(headers.get("content-type"),
                         "text/html; charset=utf-8")

    def _hold(self, card, how="FOR UPDATE"):
        holder = self._session()
        holder.execute("BEGIN")
        holder.execute(f"SELECT 1 FROM spine.cards WHERE tenant_id = %s AND "
                       f"card_id = %s {how}", (db_util.TENANT, card))
        return holder

    def _form_while_held(self, report, alarm):
        """Her repeat through the form, in its own thread; True when her
        page came back (bounded)."""
        browser = _Browser(self)
        th, bh = made._run(lambda: browser.form(report["receipt"], alarm))
        th.join(BOUND)
        return th, bh

    def _clock(self, holder):
        return holder.execute("SELECT clock_timestamp()").fetchone()[0]

    # ── the form's own rows ────────────────────────────────────────────
    def _already_sealed(self):
        """(i) Her first alarm through the form seals her card
        (`contact_attempted`, one seal): nothing is left to write."""
        report, tag = self._report()
        alarm = made._alarm(tag)
        self._page(_Browser(self).form(report["receipt"], alarm))
        self._idle()
        self.assertEqual(self.after.calls, 0, "fixture: the free row deferred")
        payload = _web_payload(report["report_id"])
        self.assertEqual(self._staged(report["card_id"]), [
            ("redirect.deflection_sealed", payload),
            ("redirect.contact_attempted", payload)])
        self._burst_live(report["report_id"], alarm)
        return report, alarm, tag

    def _r23(self):
        """(ii) R23's state: `engaged`, nothing sealed."""
        report, alarm, _, tag = self._held()
        return report, alarm, tag

    def _pre_m5a(self):
        """(iii) FIXTURE: a card sealed before M5a: `engaged` with its seal
        staged (app.py's "no backfill")."""
        report, alarm, _, tag = self._held()
        self._rows("INSERT INTO spine.event_staging (tenant_id, card_id, "
                   "literal, payload) VALUES (%s, %s, "
                   "'redirect.deflection_sealed', %s) RETURNING card_id",
                   db_util.TENANT, report["card_id"],
                   json.dumps(_web_payload(report["report_id"])))
        return report, alarm, tag

    def _release_in_flight(self):
        """(iv) A seat's own attempt (`contact_attempted`, no seal), then the
        seat's confirmation in flight: it holds her card's row,
        uncommitted."""
        from packages.spine.triage.release import confirm_handoff
        report, alarm, _, tag = self._held()
        self._age(report["card_id"])
        attempted = self._seat(
            f"/api/console/cards/{report['card_id']}/contact-attempted",
            {"reason": "Fictional: the seat called the fictional member."})
        self.assertEqual(attempted.status_code, 200, attempted.text)
        return report, alarm, tag, confirm_handoff

    def test_F1_the_form_s_rows_her_page_while_the_row_is_held(self):
        """The form's own rows. For each, a second session holds her card's
        row; her identical repeat through the form gets her page whole
        while it is held; then what is written after release:
        (i) sealed and `contact_attempted`: answered without the row,
            nothing deferred, nothing written;
        (ii) R23's state: the seal after her page waits for the row, and
             once it is free writes the seal and the advance, its staged
             moment no later than the holder's last reading of the clock;
        (iii) a pre-M5a card: the advance only, its seal still one;
        (iv) a release in flight: the seal after her page waits, then is
             refused (409) at ERROR, by status and card, and writes nothing.
        Red on the base at (ii)-(iv): her page waits for the holder."""
        rows = {
            "i": (self._already_sealed, False),
            "ii": (self._r23, True),
            "iii": (self._pre_m5a, True),
            "iv": (self._release_in_flight, True)}
        for name, (build, defers) in rows.items():
            with self.subTest(row=name):
                calls = self.after.calls
                built = build()
                report, alarm, tag = built[:3]
                card = report["card_id"]
                before = self._staged(card)
                payload = _web_payload(report["report_id"])
                if name == "iv":
                    holder = self._session()
                    holder.execute("BEGIN")
                    built[3](holder, tenant_id=db_util.TENANT, card_id=card,
                             actor_ref=SEAT,
                             reason="Fictional: the member reached the line.")
                else:
                    holder = self._hold(card)
                lines = len(self.captured.lines())
                th, bh = self._form_while_held(report, alarm)
                sent = not th.is_alive()
                if defers:
                    _until("the seal after her page waiting",
                           lambda: self._app_sessions()[1] >= 1)
                unsealed = self._staged(card)
                clock = self._clock(holder)
                holder.execute("COMMIT")
                self.assertTrue(sent, "her page waited for the holder")
                self._page(made._result(self, th, bh))
                self.assertEqual(unsealed, before)
                self._idle()
                self.assertEqual(self.after.calls - calls,
                                 1 if defers else 0)
                said = self.captured.lines()[lines:]
                if name == "i":
                    self.assertEqual((self._card(card), self._staged(card),
                                      said),
                                     (("contact_attempted", "received"),
                                      before, []))
                elif name == "ii":
                    self.assertEqual((self._card(card), self._staged(card),
                                      said),
                                     (("contact_attempted", "received"),
                                      [("redirect.deflection_sealed",
                                        payload),
                                       ("redirect.contact_attempted",
                                        payload)], []))
                    self.assertLessEqual(self._seal_moment(card), clock)
                elif name == "iii":
                    self.assertEqual((self._card(card), self._staged(card),
                                      said),
                                     (("contact_attempted", "received"),
                                      before + [("redirect.contact_attempted",
                                                 payload)], []))
                else:
                    self.assertEqual((self._card(card), self._staged(card),
                                      said),
                                     (("handoff_confirmed", "received"),
                                      before,
                                      [("ERROR", "receipt door: the seal was "
                                        f"refused (409) on card {card}")]))
                self._no_part_of_her(self.captured, report, alarm, tag)

    def test_F2_her_many_posts_while_the_row_is_held_then_one_more(self):
        """Her identical repeat three times at once through the form while a
        second session holds her card's row (R23's state): three pages, each
        while held; each request then holds one connection of the
        application's, waiting on the lock, and no more. After release: one
        seal, one advance. Her next repeat, the row held again, is answered
        without waiting and writes nothing. Red on the base: her pages wait;
        red when a deferred seal skips the lock or writes a second seal."""
        report, alarm, _, tag = self._held()
        card = report["card_id"]
        holder = self._hold(card)
        runs = [made._run(lambda b=_Browser(self): b.form(report["receipt"],
                                                          alarm))
                for _ in range(3)]
        sent = waiting._answered(runs)
        _until("three seals after her pages waiting",
               lambda: self._app_sessions()[1] >= 3)
        sessions = self._app_sessions()
        unsealed = self._staged(card)
        clock = self._clock(holder)
        holder.execute("COMMIT")
        self.assertEqual((sent, sessions, unsealed),
                         ([True, True, True], (3, 3), []))
        for th, bh in runs:
            self._page(made._result(self, th, bh))
        self._idle()
        payload = _web_payload(report["report_id"])
        sealed = [("redirect.deflection_sealed", payload),
                  ("redirect.contact_attempted", payload)]
        self.assertEqual((self._card(card), self._staged(card)),
                         (("contact_attempted", "received"), sealed))
        self.assertLessEqual(self._seal_moment(card), clock)
        holder = self._hold(card)
        th, bh = self._form_while_held(report, alarm)
        sent = not th.is_alive()
        waits = self._app_sessions()[1]
        holder.execute("COMMIT")
        self.assertEqual((sent, waits, self.after.calls), (True, 0, 3))
        self._page(made._result(self, th, bh))
        self.assertEqual(self._staged(card), sealed)
        self.assertEqual(self.captured.lines(), [])
        self._no_part_of_her(self.captured, report, alarm, tag)

    def test_F3_the_seal_after_her_page_and_her_page_s_own_seal_at_once(self):
        """R23's state, her card's row held. Her repeat through the form
        defers its seal; then her member page confirms its render through
        its own route, which waits as before. After release the seal after
        her page, queued first, writes; the member page's answer is
        `already_sealed`, whole; one seal, one advance."""
        report, alarm, _, tag = self._held()
        card = report["card_id"]
        holder = self._hold(card)
        th, bh = self._form_while_held(report, alarm)
        sent = not th.is_alive()
        _until("the seal after her page waiting",
               lambda: self._app_sessions()[1] >= 1)
        tm, bm = made._run(lambda: self.client.post(
            f"/api/reports/{report['report_id']}/deflection-rendered",
            json={"render_token": report["render_token"]}))
        member_waited = cure._wait_or_done(self.conn, 2, tm)
        holder.execute("COMMIT")
        self.assertTrue(sent, "her page waited for the holder")
        self._page(made._result(self, th, bh))
        member = made._result(self, tm, bm)
        self._idle()
        self.assertEqual((member_waited, member.status_code, member.json()),
                         (True, 200, ALREADY))
        payload = _web_payload(report["report_id"])
        self.assertEqual((self._card(card), self._staged(card)),
                         (("contact_attempted", "received"),
                          [("redirect.deflection_sealed", payload),
                           ("redirect.contact_attempted", payload)]))
        self._no_part_of_her(self.captured, report, alarm, tag)

    def _born(self, report):
        """The emergency her contest was born on (issue 1063)."""
        [(born,)] = self._rows(
            "SELECT concerns->'emergency' FROM spine.appeals WHERE "
            "tenant_id = %s AND concerns->>'report_id' = %s",
            db_util.TENANT, report["report_id"])
        self.assertIsNotNone(born, "fixture: no emergency was born")
        return born

    def _first_alarm_born_and_held(self, then):
        """Her card is closed (not the campus's); her first alarm through the
        form is born on a new emergency card (issue 1063). Paused after her
        contest committed and her status was read, a second session takes
        the born card's row; released, the form's seal finds it held. `then`
        runs inside the holder's transaction before it commits."""
        from packages.spine.api import receipt_door
        report, tag = self._report()
        alarm = made._alarm(tag)
        self._close(report["card_id"], "closed_not_campus")
        pause = cure._PauseAfter(receipt_door.status)
        with mock.patch.object(receipt_door, "status", pause):
            browser = _Browser(self)
            th, bh = made._run(lambda: browser.form(report["receipt"], alarm))
            self.assertTrue(pause.entered.wait(BOUND),
                            "fixture: her contest never reached its status")
            born = self._born(report)
            holder = self._hold(born["card_id"])
            pause.go.set()
            th.join(BOUND)
            sent = not th.is_alive()
            _until("the seal after her page waiting",
                   lambda: self._app_sessions()[1] >= 1)
            then(holder, born)
            clock = self._clock(holder)
            holder.execute("COMMIT")
            self._idle()
        self.assertTrue(sent, "her page waited for the born card's holder")
        self._page(made._result(self, th, bh))
        return report, alarm, tag, born, clock

    def test_F4_the_seal_after_her_page_is_on_the_card_her_emergency_was_born_on(self):
        """The seal after her page is the born report's, on the born card:
        its seal and advance, staged no later than the holder's clock; her
        own card, closed, gets nothing. Red when the deferred seal is her
        own report's."""
        report, alarm, tag, born, clock = self._first_alarm_born_and_held(
            lambda holder, born: None)
        payload = _web_payload(born["report_id"])
        self.assertEqual(
            (self._card(born["card_id"]), self._staged(born["card_id"])),
            (("contact_attempted", "received"),
             [("redirect.deflection_sealed", payload),
              ("redirect.contact_attempted", payload)]))
        self.assertLessEqual(self._seal_moment(born["card_id"]), clock)
        self.assertEqual(self._staged(report["card_id"]), [])
        self.assertEqual(self.captured.lines(), [])
        self._no_part_of_her(self.captured, report, alarm, tag)

    def test_F5_a_refused_seal_after_her_page_names_the_born_card(self):
        """FIXTURE: the born card's holder releases it (`handoff_confirmed`)
        before letting go. The seal after her page is refused (409), said at
        ERROR by status and the born card, nothing written on either card.
        Red when the line names her own card or says part of her."""
        def release(holder, born):
            holder.execute("UPDATE spine.cards SET overlay = "
                           "'handoff_confirmed' WHERE tenant_id = %s AND "
                           "card_id = %s", (db_util.TENANT, born["card_id"]))
        report, alarm, tag, born, _ = self._first_alarm_born_and_held(release)
        self.assertEqual(
            (self._staged(born["card_id"]), self._staged(report["card_id"]),
             self.captured.lines()),
            ([], [], [("ERROR", "receipt door: the seal was refused (409) on "
                       f"card {born['card_id']}")]))
        self._no_part_of_her(self.captured, report, alarm, tag)

    def test_F6_a_key_share_holder_her_page_first_then_the_seal(self):
        """A holder that takes only a key-share lock on her card (as another
        member's appeal insert does): her contest's fold does not wait for
        it, the seal's FOR UPDATE would. Her page comes while it is held;
        the seal is written after release."""
        report, alarm, _, tag = self._held()
        card = report["card_id"]
        holder = self._hold(card, "FOR KEY SHARE")
        th, bh = self._form_while_held(report, alarm)
        sent = not th.is_alive()
        _until("the seal after her page waiting",
               lambda: self._app_sessions()[1] >= 1)
        clock = self._clock(holder)
        holder.execute("COMMIT")
        self.assertTrue(sent, "her page waited for the key-share holder")
        self._page(made._result(self, th, bh))
        self._idle()
        payload = _web_payload(report["report_id"])
        self.assertEqual((self._card(card), self._staged(card)),
                         (("contact_attempted", "received"),
                          [("redirect.deflection_sealed", payload),
                           ("redirect.contact_attempted", payload)]))
        self.assertLessEqual(self._seal_moment(card), clock)
        self._no_part_of_her(self.captured, report, alarm, tag)

    def test_F7_her_next_request_on_the_same_connection_is_answered(self):
        """Her browser keeps its connection: after her page, it reads her
        receipt's status page on the same connection while the seal after
        her page still waits for the row: answered 200, the row still held,
        nothing sealed yet."""
        report, alarm, _, tag = self._held()
        card = report["card_id"]
        holder = self._hold(card)
        browser = _Browser(self)
        tf, bf = made._run(lambda: browser.form(report["receipt"], alarm))
        tf.join(BOUND)
        sent = not tf.is_alive()
        _until("the seal after her page waiting",
               lambda: self._app_sessions()[1] >= 1)
        tr, br = made._run(lambda: browser.read(report["receipt"]))
        tr.join(BOUND)
        read = not tr.is_alive()
        unsealed = (self._staged(card), self.after.ended)
        status_page = self.client.get(f"/r/{report['receipt']}")
        holder.execute("COMMIT")
        self.assertEqual((sent, read, unsealed), (True, True, ([], 0)))
        self._page(made._result(self, tf, bf))
        status, _, text = made._result(self, tr, br)
        self.assertEqual((status, text),
                         (status_page.status_code, status_page.text))
        self.assertEqual(status, 200)
        self._idle()
        self.assertEqual(len(self._staged(card)), 2)
        self._no_part_of_her(self.captured, report, alarm, tag)

    def test_F8_a_database_fault_in_the_seal_after_her_page(self):
        """The seal after her page waits for the row; its session is ended
        by the database (a fault on its own connection). Said at WARNING, by
        class and card, nothing written; her page was already hers."""
        report, alarm, _, tag = self._held()
        card = report["card_id"]
        holder = self._hold(card)
        th, bh = self._form_while_held(report, alarm)
        sent = not th.is_alive()
        _until("the seal after her page waiting",
               lambda: self._app_sessions()[1] >= 1)
        [(ended,)] = self._rows(
            "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE "
            "usename = %s AND wait_event_type = 'Lock'", waiting.APP_LOGIN)
        self._idle()
        holder.execute("COMMIT")
        self.assertEqual((sent, ended), (True, True))
        self._page(made._result(self, th, bh))
        self.assertEqual((self._card(card), self._staged(card),
                          self.captured.lines()),
                         (("engaged", "received"), [],
                          [("WARNING", "receipt door: the seal failed "
                            f"(AdminShutdown) on card {card}")]))
        self._no_part_of_her(self.captured, report, alarm, tag)

    def test_F10_anything_the_seal_after_her_page_raises_is_said_never_raised(self):
        """FIXTURE: the door's connection factory fails, with an error that
        is not the database's, when the seal after her page asks it for its
        connection. Said at WARNING, by class and card; nothing written;
        her page was already hers. Red when the after-response work lets an
        error escape to the server."""
        import inspect
        from packages.spine.api import app as app_module
        report, alarm, _, tag = self._held()
        card = report["card_id"]
        real = app_module._conn

        def failing():
            if any(f.function == "_seal_after_page" for f in inspect.stack()):
                raise RuntimeError("fictional fault outside the database")
            return real()
        with mock.patch.object(app_module, "_conn", failing):
            holder = self._hold(card)
            th, bh = self._form_while_held(report, alarm)
            sent = not th.is_alive()
            self._idle()
            holder.execute("COMMIT")
        self.assertTrue(sent, "her page waited for the holder")
        self._page(made._result(self, th, bh))
        self.assertEqual((self.after.calls, self._card(card),
                          self._staged(card), self.captured.lines()),
                         (1, ("engaged", "received"), [],
                          [("WARNING", "receipt door: the seal failed "
                            f"(RuntimeError) on card {card}")]))
        self._no_part_of_her(self.captured, report, alarm, tag)

    def test_F9_pass_1c_nominates_her_old_card_while_the_seal_waits(self):
        """Her card, engaged by her first alarm, is past pass 1c's clock (its
        age is `created_at`; FIXTURE). Her repeat's seal after her page
        waits for the row; the handoff sweep nominates her card (no render
        confirmed yet) and its discovery waits behind it. After release the
        seal is written first, so the episode's origin is the seal's staged
        moment (`callback_stage`, its first deadline 60 s later), no later
        than the holder's clock. Red when the seal's transaction begins only
        once the row is free."""
        from packages.spine.triage import handoff
        report, alarm, _, tag = self._held()
        card = report["card_id"]
        self._age(card)
        holder = self._hold(card)
        th, bh = self._form_while_held(report, alarm)
        sent = not th.is_alive()
        _until("the seal after her page waiting",
               lambda: self._app_sessions()[1] >= 1)
        sweeper = self._session()
        ts, bs = made._run(lambda: handoff.sweep(
            sweeper, tenant_id=db_util.TENANT, fake=None,
            claimant="fictional-seal-690"))
        swept_waited = cure._wait_or_done(self.conn, 2, ts)
        clock = self._clock(holder)
        holder.execute("COMMIT")
        self.assertEqual((sent, swept_waited), (True, True))
        self._page(made._result(self, th, bh))
        self._idle()
        out = made._result(self, ts, bs)
        self.assertEqual([f for f in out["failures"]
                          if card in f.values()], [], out)
        [(basis, origin, due)] = self._rows(
            "SELECT origin_basis, origin_at, first_due_at FROM "
            "spine.emergency_handoffs WHERE tenant_id = %s AND card_id = %s",
            db_util.TENANT, card)
        self.assertEqual((basis, (due - origin).total_seconds()),
                         ("callback_stage", 60))
        self.assertLessEqual(origin, clock)
        self.assertEqual(self._card(card), ("contact_attempted", "received"))
        self._no_part_of_her(self.captured, report, alarm, tag)


@_with_fixtures
class TheReceivingSide(unittest.TestCase):
    """The doors and the beat as the application's own login, the governed
    handoff to its page at the fictional pager. One class database
    (`start_db`)."""

    @classmethod
    def setUpClass(cls):
        import importlib
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")
        waiting._make_app_login(cls)
        _serve(cls)

    def setUp(self):
        from packages.spine.tests import test_governed_handoff as gh
        gh.handoff_fixture(self)
        self.conn.execute(
            "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
            "VALUES (%s, %s) ON CONFLICT DO NOTHING", (db_util.TENANT, ONCALL))
        gh.cutc_ratify(self)
        gh.handoff_login(self)
        roster = self.client.put("/api/console/oncall/roster", json={
            "primary_ref": ONCALL, "primary_endpoint": EP_PAGER})
        self.client.cookies.clear()
        self.assertEqual(roster.status_code, 200, roster.text)
        _as_the_application(self)

    def _paged(self, card, own):
        """Once its first deadline has passed on the database's clock: one
        page for her card at the fictional pager."""
        from packages.spine import page_delivery, worker
        from packages.spine.tests import test_governed_handoff as gh
        from packages.spine.tests import test_page_delivery as pd
        [attempt] = gh.cutc_attempts(self, card)
        gh.cutc_after_entry(self, attempt["attempt_id"])
        wire = pd.FakeWire()
        later = worker.beat(own, tenant_id=db_util.TENANT, adapter=wire,
                            claimant="fictional-seal-690")
        pages = self._rows("SELECT page_id::text, subject_kind FROM "
                           "spine.pages WHERE tenant_id = %s AND card_id = %s",
                           db_util.TENANT, card)
        self.assertEqual([kind for _, kind in pages], ["emergency_handoff"],
                         later)
        [(page, _)] = pages
        self.assertEqual([(e, b) for e, b, _ in wire.sent if page in b],
                         [(EP_PAGER, page_delivery.PAGE_BODY.format(
                             page_id=page))],
                         "the on-call's pager received no single page")

    def _episodes(self, card):
        return self._rows("SELECT count(*) FROM spine.emergency_handoffs "
                          "WHERE tenant_id = %s AND card_id = %s",
                          db_util.TENANT, card)[0][0]

    def test_a_her_repeat_through_the_form_while_the_call_is_in_flight(self):
        """Her first alarm through the form seals her card, and the handoff
        dispatches it: one beat of the worker, as the application, is paused
        inside the fake's `accept`, holding her card's row (seen: a probe's
        NOWAIT is refused). Her identical repeat through the form gets her
        page whole while the call is in flight, nothing deferred. After
        release: one seal, one episode, and one page at the fictional pager
        once it is due. Red on the base: her page waits for the beat."""
        from packages.spine import worker
        from packages.spine.tests import test_governed_handoff as gh
        report, tag = self._report()
        card = report["card_id"]
        alarm = made._alarm(tag)
        self._page_of(_Browser(self).form(report["receipt"], alarm))
        self.assertEqual(self._card(card), ("contact_attempted", "received"))
        gh.handoff_fold(self)
        self._burst_live(report["report_id"], alarm)
        path, fake = gh.cutc_fake(self)
        real, asked = fake.accept, []
        entered, go = threading.Event(), threading.Event()

        def accept(request, *, entry):
            asked.append(json.loads(request)["episode_id"])
            if not entered.is_set():
                entered.set()
                if not go.wait(BOUND):
                    raise AssertionError("fixture: the call was never "
                                         "released")
            return real(request, entry=entry)
        fake.accept = accept   # the instance's call; its type is unchanged
        own = worker._connect(self.app_dsn, db_util.TENANT)
        self.addCleanup(own.close)
        tb, bb = made._run(lambda: worker.beat(
            own, tenant_id=db_util.TENANT, adapter=fake,
            claimant="fictional-seal-690"))
        self.addCleanup(go.set)
        self.assertTrue(entered.wait(BOUND),
                        "fixture: the beat never called the provider")
        probe = self._session()
        with self.assertRaises(psycopg.errors.LockNotAvailable,
                               msg="fixture: the beat does not hold her "
                                   "card's row"):
            probe.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                          "AND card_id = %s FOR UPDATE NOWAIT",
                          (db_util.TENANT, card))
        browser = _Browser(self)
        th, bh = made._run(lambda: browser.form(report["receipt"], alarm))
        th.join(BOUND)
        in_flight = (not th.is_alive(), tb.is_alive() and not go.is_set())
        go.set()
        out = made._result(self, tb, bb)
        self._idle()
        self.assertEqual(in_flight, (True, True),
                         "her page waited for the provider call")
        self._page_of(made._result(self, th, bh))
        self.assertEqual((out["errors"], self.after.calls), ({}, 0), out)
        episode = gh.cutc_episode(self, card)
        self.assertEqual(asked, [episode["episode_id"]])
        self.assertEqual(gh.cutc_store(path, db_util.TENANT)[1],
                         {"accepted": 1})
        self.assertEqual((len([r for r in self._staged(card)
                               if r[0] == "redirect.deflection_sealed"]),
                          self._episodes(card)), (1, 1))
        self._paged(card, own)
        self._no_part_of_her(self.captured, report, alarm, tag)

    def _page_of(self, answer):
        from packages.spine.api import receipt_door
        status, _, text = answer
        self.assertEqual((status, text),
                         (200, receipt_door.deflection_page(queued=False)))

    def test_b_r23_s_state_her_page_first_the_seal_then_pass_1(self):
        """Decision 1. Her first alarm through the JSON door engages her card
        and seals nothing. A second session holds her card FOR UPDATE. Her
        identical repeat through the form folds, and her page's bytes reach
        the client while the row is still held, with no seal staged yet.
        Before releasing, the holder reads the database's clock: the seal's
        staged moment is not later than that read. After release: one seal,
        `contact_attempted`, one episode opened by pass 1 with its origin at
        that staged moment, and one page at the pager once it is due."""
        from packages.spine import worker
        from packages.spine.tests import test_governed_handoff as gh
        report, alarm, first, tag = self._held()
        card = report["card_id"]
        holder = self._session()
        holder.execute("BEGIN")
        holder.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s AND "
                       "card_id = %s FOR UPDATE", (db_util.TENANT, card))
        browser = _Browser(self)
        th, bh = made._run(lambda: browser.form(report["receipt"], alarm))
        th.join(BOUND)
        sent = not th.is_alive()
        _until("the seal after her page waiting",
               lambda: self._app_sessions()[1] >= 1)
        unsealed = self._staged(card)
        clock = holder.execute("SELECT clock_timestamp()").fetchone()[0]
        holder.execute("COMMIT")
        self.assertEqual((sent, unsealed), (True, []),
                         "her page waited for the holder, or the seal was "
                         "written while the row was held")
        self._page_of(made._result(self, th, bh))
        self._idle()
        self.assertEqual(self._appeals(report["report_id"]), [first])
        payload = _web_payload(report["report_id"])
        self.assertEqual((self._card(card), self._staged(card)),
                         (("contact_attempted", "received"),
                          [("redirect.deflection_sealed", payload),
                           ("redirect.contact_attempted", payload)]))
        moment = self._seal_moment(card)
        self.assertLessEqual(moment, clock)
        gh.handoff_fold(self)
        path, fake = gh.cutc_fake(self)
        own = worker._connect(self.app_dsn, db_util.TENANT)
        self.addCleanup(own.close)
        out = worker.beat(own, tenant_id=db_util.TENANT, adapter=fake,
                          claimant="fictional-seal-690")
        self.assertEqual(out["errors"], {}, out)
        episode = gh.cutc_episode(self, card)
        self.assertEqual(episode["origin_basis"], "callback_stage", episode)
        [(origin, due)] = self._rows(
            "SELECT origin_at, first_due_at FROM spine.emergency_handoffs "
            "WHERE tenant_id = %s AND card_id = %s", db_util.TENANT, card)
        self.assertLessEqual(origin, clock)
        self.assertEqual((due - origin).total_seconds(), 60)
        self.assertEqual(gh.cutc_store(path, db_util.TENANT)[1],
                         {"accepted": 1})
        self.assertEqual(self._episodes(card), 1)
        self._paged(card, own)
        self._no_part_of_her(self.captured, report, alarm, tag)


if __name__ == "__main__":
    unittest.main()
