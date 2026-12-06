"""A PAGE OPENED BY A LINK THAT IS ITS OWN KEY IS NEVER FRAMED, INDEXED OR
SCRIPTED (issue 1112).

Three kinds of page are opened by a link that is itself the key, with no
sign-in: the reporter's "did the fix hold?" ask (`/n/{token}`, whose No
reopens the work), her receipt (`/r/{receipt}`, whose form files a contest
in her name) and the email opt-out (`/stop-email/{token}`, whose button stops
routine campus email to that address). A link like that travels. Until this
change those pages carried three headers (no referrer, no sniffing, no
cache); the notice page and the ask door carried six. These witnesses hold
every HTML answer of those doors to the six, the notice page's 200 to its
own six (`form-action 'none'`), and every answer the change leaves alone to
main's bytes.

**THE WAYS IT CAN FAIL, NAMED BEFORE THE CODE (the charge's list):**
  * the constant weakened while every test that reads it stays green: the
    six values are written out here as literal text (`SIX`, `NOTICE_SIX`),
    never read from the product;
  * the notice page left at `form-action 'self'`, or losing a header;
  * one call site cured by hand and a sibling forgotten: the 422, the 503,
    the deflection page queued and engaged, an un-anchored appeal's own
    page, `_appeal`'s refusal, the ride-back page and its thanks, both
    opt-out pages;
  * one refusal of a door given headers its sibling lacks (an oracle): an
    unknown, a forged, a spent and another campus's token or receipt, and
    the loser of two racing POSTs of one opt-out link;
  * a JSON refusal or a framework answer (a trailing slash's redirect, a
    405, a non-UUID token's 422, an unhandled fault's 500) that moves;
  * a form the policy would refuse, or a page that loads something the
    policy blocks;
  * a page added later, on the app or in an included router, that escapes
    the table.

**WHAT IS READ.** Every page through its public door, as the person holding
the link receives it: the ride-back link from the body the fake SMS wire
sent, the opt-out link and the notice link from the bodies the fake wires
sent, her receipt from `POST /api/reports`. The routes' own connections run
as the deploy's restricted role (`spine_app`), so row security binds them.
The table's rows are read from the app's resolved route table (included
routers resolved through `effective_candidates()`, as
`test_console_route_guard.py`'s census reads it), never retyped.

**BORROWED, SAID SO.** The ride-back campus, walk, approval and beat are
`test_verification.RideBack`'s, by inheritance with every inherited witness
bound to `None` (`test_wired_worker.TheRideBackBlip`'s precedent), so only
this module's witnesses are collected here. The opt-out's send and reads are
`test_notice_page.EmailStopLink`'s, borrowed by name (`JourneyOne`'s
precedent), over a campus this module builds as that class builds its own.
The forced race is `EmailStopLink`'s own construction, copied.

Fictional campus, seats and identities only (`example.edu`, `555-01xx`).
"""
import json
import os
import pathlib
import re
import sys
import tempfile
import threading
import time
import unittest
import uuid
from contextlib import contextmanager
from html.parser import HTMLParser
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_notice_page as tnp  # noqa: E402
from packages.spine.tests import test_verification as tv  # noqa: E402

T1 = db_util.TENANT

#: THE SIX, AS LITERAL TEXT (the charge's first way to fail): a constant
#: weakened in the product reds here, because nothing here reads it.
SIX = {"Referrer-Policy": "no-referrer",
       "X-Content-Type-Options": "nosniff",
       "Cache-Control": "no-store",
       "Content-Security-Policy": ("default-src 'none'; style-src "
                                   "'unsafe-inline'; base-uri 'none'; "
                                   "form-action 'self'; "
                                   "frame-ancestors 'none'"),
       "X-Frame-Options": "DENY",
       "X-Robots-Tag": "noindex, nofollow, noarchive"}
#: The notice page's 200s, exactly as they are on main (#833): the same six,
#: with no form allowed at all.
NOTICE_SIX = {**SIX,
              "Content-Security-Policy": ("default-src 'none'; style-src "
                                          "'unsafe-inline'; base-uri 'none'; "
                                          "form-action 'none'; "
                                          "frame-ancestors 'none'")}
#: Main's JSON refusals, byte for byte (the change leaves them alone).
NOTICE_MISS = b'{"detail":"no such notice page"}'
STOP_REFUSED = (b'{"detail":"This link stops nothing: it is not one this '
                b'campus sent, it was already used, email to this address '
                b'is already stopped, or this campus now checks links with a '
                b'different key than the one that signed it."}')
#: A receipt-shaped string no key signed (test_member_door's NOWHERE).
NOWHERE = "A" * 43
#: Another campus: a tenant id no row names.
ELSEWHERE = "00000000-0000-4000-8000-00000000f112"
#: An emergency phrasing the tripwire takes (test_appeals' own).
ALARM = "Someone is trapped in the Loop Hall lift right now."


def _page_set(r, policy):
    """What the page must carry, whole: the policy, its type and its
    length, and nothing else."""
    return sorted([(k.lower(), v) for k, v in policy.items()]
                  + [("content-length", str(len(r.content))),
                     ("content-type", "text/html; charset=utf-8")])


def _json_set(body):
    """Main's JSON answer's whole header set: its type and length only."""
    return sorted([("content-length", str(len(body))),
                   ("content-type", "application/json")])


def _answer(r):
    return r.status_code, r.content, sorted(r.headers.multi_items())


class _Loads(HTMLParser):
    """Everything on a page that the six's policy would block or that would
    leave this origin: a script, a stylesheet, an image, a frame, a plugin,
    a base, a refresh, an event handler; and every form target, link and
    button target that is not a path on this origin."""

    BLOCKED = {"script", "link", "style", "img", "iframe", "frame",
               "frameset", "object", "embed", "applet", "base", "audio",
               "video", "source", "track", "picture", "svg", "math",
               "portal", "noscript"}
    LOADS = {"src", "srcset", "background", "poster", "data", "codebase",
             "ping", "manifest"}

    def __init__(self):
        super().__init__()
        self.problems, self.forms, self.targets = [], 0, []

    @staticmethod
    def _own(value):
        return (value is not None and value.startswith("/")
                and not value.startswith("//") and "\\" not in value)

    def handle_starttag(self, tag, attrs):
        if tag in self.BLOCKED:
            self.problems.append(f"<{tag}>")
        if tag == "meta" and any(k == "http-equiv" for k, _ in attrs):
            self.problems.append("<meta http-equiv>")
        if tag == "form":
            self.forms += 1
        for k, v in attrs:
            if k.startswith("on") or k in self.LOADS:
                self.problems.append(f"<{tag} {k}>")
            if k in ("action", "formaction", "href", "xlink:href"):
                self.targets.append(v)
                if not self._own(v):
                    self.problems.append(f"<{tag} {k}={v!r}>")

    handle_startendtag = handle_starttag


def _loads(text):
    reader = _Loads()
    reader.feed(text)
    reader.close()
    return reader


@contextmanager
def _app_role(roles):
    """The route's own connection as the deploy's restricted role
    (`test_member_door._as_app`'s pattern): row security binds it."""
    conn = psycopg.connect(db_util.DSN, autocommit=True)
    try:
        conn.execute("SET ROLE spine_app")
        roles.append(conn.execute("SELECT current_user").fetchone()[0])
        yield conn
    finally:
        conn.close()


# ── the table ────────────────────────────────────────────────────────────
#: How each HTML row is decided, and the witnesses here that drive it. A
#: route the resolved table serves as `HTMLResponse` and that has no row
#: here reds `test_every_HTML_route_has_a_decided_row` until its row is
#: decided.
SIX_POLICY = "the six (form-action 'self')"
DECIDED = {
    "GET /r/{receipt}": (SIX_POLICY, (
        "HerReceipt.test_her_page_her_appeals_page_and_every_refusal_"
        "carry_the_six",
        "HerReceipt.test_the_outage_page_carries_the_six")),
    "POST /r/{receipt}": (SIX_POLICY, (
        "HerReceipt.test_every_answer_to_a_contest_from_her_page_carries_"
        "the_six",
        "HerReceipt.test_her_page_her_appeals_page_and_every_refusal_"
        "carry_the_six",
        "HerReceipt.test_the_outage_page_carries_the_six")),
    "GET /n/{token}": (SIX_POLICY + "; a notice's own 200: NOTICE_SIX", (
        "TheRideBackAsk.test_her_ask_and_its_thanks_carry_the_six_and_her_"
        "No_reopens_the_work",
        "TheOptOut.test_the_notice_page_keeps_its_own_six")),
    "POST /n/{token}/{word}": (SIX_POLICY, (
        "TheRideBackAsk.test_her_ask_and_its_thanks_carry_the_six_and_her_"
        "No_reopens_the_work",)),
    "GET /stop-email/{token}": (SIX_POLICY, (
        "TheOptOut.test_both_opt_out_pages_carry_the_six_and_one_stop_is_"
        "written",)),
    "POST /stop-email/{token}": (SIX_POLICY, (
        "TheOptOut.test_both_opt_out_pages_carry_the_six_and_one_stop_is_"
        "written",
        "TheOptOut.test_two_RACING_POSTs_the_winner_carries_the_six_the_"
        "loser_is_mains")),
    # the ask door's own policy (`ask_door.DoorPolicy`), held whole by
    # `test_ask_a_named_human`; driven here once, to show the two doors
    # send one policy
    "GET /ask": ("the ask door's own (DoorPolicy)", (
        "HerReceipt.test_the_ask_door_and_her_receipt_send_one_policy",)),
    "POST /ask": ("the ask door's own (DoorPolicy)", ()),
    "GET /ask/{token}": ("the ask door's own (DoorPolicy)", ()),
    "POST /ask/report": ("the ask door's own (DoorPolicy)", ()),
}
#: Routes that answer HTML without declaring it, added by name.
BY_NAME = {
    # its refusal of an appeal whose receipt is not hers is the receipt
    # door's refusal page
    "POST /api/reports": (SIX_POLICY + " on its HTML refusal", (
        "HerReceipt.test_her_page_her_appeals_page_and_every_refusal_"
        "carry_the_six",)),
}
#: Excluded, with the reason.
EXCLUDED = {
    # the console's shell (issue 1061), served by `mount_console` when the
    # console is built, at her link's path plus a slash or a deeper segment
    # too: not this change
    "GET /{spa_path:path}": "the console's shell, issue 1061",
}


def _html_rows(app):
    """`VERB /path` for every route the app SERVES whose response class is
    `HTMLResponse`, read through the resolved table: an included router's
    wrapper is asked for its routes (`effective_candidates()`), a mount is
    descended. A flat walk of `app.routes` misses the routers."""
    from fastapi.datastructures import DefaultPlaceholder
    from fastapi.responses import HTMLResponse
    rows, every, seen = [], [], set()

    def take(route, mount):
        if id(route) in seen:
            return
        seen.add(id(route))
        if hasattr(route, "effective_candidates"):
            for kid in (list(route.effective_candidates())
                        + list(route.effective_low_priority_routes())):
                take(kid, mount)
            return
        path = mount + (getattr(route, "path", "") or "")
        for kid in getattr(route, "routes", None) or ():
            take(kid, path)
        methods = set(getattr(route, "methods", None) or ())
        cls = getattr(route, "response_class", None)
        if isinstance(cls, DefaultPlaceholder):
            cls = cls.value
        for verb in sorted(methods - {"HEAD", "OPTIONS"} or methods):
            every.append(f"{verb} {path}")
            if isinstance(cls, type) and issubclass(cls, HTMLResponse):
                rows.append(f"{verb} {path}")
    for route in app.routes:
        take(route, "")
    return rows, every


class OneTable(unittest.TestCase):
    """The table, read from the product; no database."""

    def test_every_HTML_route_has_a_decided_row(self):
        from fastapi import FastAPI

        from packages.spine.api import app as api
        rows, every = _html_rows(api.app)
        self.assertEqual(len(rows), len(set(rows)), rows)
        self.assertEqual(sorted(rows), sorted(DECIDED),
                         "an HTML route has no decided row, or a row no "
                         "route serves")
        # included routers were resolved: the ask door's routes are there
        self.assertTrue({r for r in DECIDED if "/ask" in r} <= set(rows))
        for row in BY_NAME:
            self.assertIn(row, every, f"{row}: no such route")
        # the excluded row is the path the console's mount really adds
        with tempfile.TemporaryDirectory() as dist:
            probe = FastAPI()
            api.mount_console(probe, pathlib.Path(dist))
            self.assertTrue(set(EXCLUDED) <= set(_html_rows(probe)[1]),
                            "the excluded row is not the console's catch-all")
        # every named witness exists in this module
        here = sys.modules[__name__]
        for row, (_policy, witnesses) in {**DECIDED, **BY_NAME}.items():
            for name in witnesses:
                cls, _, test = name.partition(".")
                self.assertTrue(callable(getattr(getattr(here, cls), test,
                                                 None)),
                                f"{row}: no witness {name}")

    def test_the_constant_is_the_ask_doors_policy_and_the_notice_keeps_none(
            self):
        """The two constants, whole, against the literal text (a witness of
        one part, for the first way to fail: every route witness below
        drives the doors)."""
        from packages.spine.api import app as api
        from packages.spine.api.ask_door import HEADERS
        self.assertEqual(api._PAGE_HEADERS, SIX)
        self.assertEqual(dict(HEADERS), SIX, "the two doors' policies differ")
        self.assertEqual(api._NOTICE_PAGE_HEADERS, NOTICE_SIX)


class TheFrameworkAnswersStayMains(unittest.TestCase):
    """Every answer the framework makes itself stays main's, byte for byte:
    a trailing slash's redirect, a 405, a non-UUID token's 422 and the 500
    for a fault no handler catches. No database: each is answered before a
    connection opens, or by a connection that fails."""

    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ, {"SPINE_TENANT_ID": T1})
        env.start()
        cls.addClassCleanup(env.stop)
        from fastapi.testclient import TestClient

        from packages.spine.api import app as api
        cls.api = api
        cls.client = TestClient(api.app, raise_server_exceptions=False)
        cls.addClassCleanup(cls.client.close)

    def test_redirects_405s_422s_and_500s_are_mains(self):
        from packages.spine.api import receipt_door
        token = str(uuid.uuid4())
        get = self.client.get
        method_refused = b'{"detail":"Method Not Allowed"}'
        invalid = (b'{"detail":[{"type":"uuid_parsing","loc":["path"],'
                   b'"msg":"Invalid input."}]}')
        server = b"Internal Server Error"
        answers = {
            "r slash": (get(f"/r/{NOWHERE}/", follow_redirects=False),
                        307, b"", [("content-length", "0"), (
                            "location", f"http://testserver/r/{NOWHERE}")]),
            "stop slash": (get("/stop-email/x/", follow_redirects=False),
                           307, b"", [("content-length", "0"), (
                               "location", "http://testserver/stop-email/x")]),
            "n slash": (get(f"/n/{token}/", follow_redirects=False),
                        307, b"", [("content-length", "0"), (
                            "location", f"http://testserver/n/{token}")]),
            "r put": (self.client.put(f"/r/{NOWHERE}"), 405, method_refused,
                      [("allow", "GET")] + _json_set(method_refused)),
            "stop put": (self.client.put("/stop-email/x"), 405,
                         method_refused,
                         [("allow", "GET")] + _json_set(method_refused)),
            "n put": (self.client.put(f"/n/{token}"), 405, method_refused,
                      [("allow", "GET")] + _json_set(method_refused)),
            "n answer get": (get(f"/n/{token}/no"), 405, method_refused,
                             [("allow", "POST")] + _json_set(method_refused)),
            "n 422": (get("/n/not-a-uuid"), 422, invalid, _json_set(invalid)),
            "n answer 422": (self.client.post("/n/not-a-uuid/no"), 422,
                             invalid, _json_set(invalid)),
        }
        plain = sorted([("content-length", str(len(server))),
                        ("content-type", "text/plain; charset=utf-8")])
        with mock.patch.object(receipt_door, "read",
                               side_effect=RuntimeError("fictional fault")):
            answers["r 500"] = (get(f"/r/{NOWHERE}"), 500, server, plain)
            answers["r post 500"] = (
                self.client.post(f"/r/{NOWHERE}", data={"why": "x"}), 500,
                server, plain)
        with mock.patch.object(self.api, "read_email_stop_token",
                               side_effect=RuntimeError("fictional fault")):
            answers["stop 500"] = (get("/stop-email/x"), 500, server, plain)
            answers["stop post 500"] = (self.client.post("/stop-email/x"),
                                        500, server, plain)
        with mock.patch.object(self.api, "_conn",
                               side_effect=RuntimeError("fictional fault")):
            answers["n 500"] = (get(f"/n/{token}"), 500, server, plain)
            answers["n answer 500"] = (self.client.post(f"/n/{token}/no"),
                                       500, server, plain)
        for name, (r, status, body, headers) in answers.items():
            with self.subTest(answer=name):
                self.assertEqual(_answer(r), (status, body, sorted(headers)),
                                 f"{name} is not main's answer")


class _AppRole:
    """Each route connection of a block as `spine_app`, counted."""

    def _as_app(self):
        self.roles = []
        return mock.patch.object(self.api, "_conn",
                                 lambda: _app_role(self.roles))

    def _bound(self):
        self.assertTrue(self.roles, "no route connection was opened")
        self.assertEqual(set(self.roles), {"spine_app"})

    def _door_page(self, r, policy, label, status=200):
        """A page of the door, whole: status, its header set, and nothing on
        it the policy would block or that leaves this origin."""
        self.assertEqual(r.status_code, status, f"{label}: {r.text[:200]}")
        self.assertEqual(sorted(r.headers.multi_items()),
                         _page_set(r, policy), f"{label}: not the policy")
        self.assertEqual(_loads(r.text).problems, [],
                         f"{label}: loads or targets outside the policy")
        return r


# ── her receipt ──────────────────────────────────────────────────────────
class HerReceipt(_AppRole, unittest.TestCase):
    """`/r/{receipt}`, its contest by POST, `_appeal`'s refusal on
    `POST /api/reports`, and the ask door's form beside them."""

    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": db_util.DSN,
            "SPINE_TENANT_ID": T1,
            "SPINE_SESSION_SECRET": "test-session-secret",
        })
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        from fastapi.testclient import TestClient

        from packages.spine.api import app as api
        cls.api = api
        # she never signs in and holds nothing but her link
        cls.her = TestClient(api.app, raise_server_exceptions=False)
        cls.addClassCleanup(cls.her.close)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)

    def setUp(self):
        from packages.spine.intake import damper
        self.her.cookies.clear()
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))
        self.enterContext(mock.patch.dict(
            damper.BURST, {"window_seconds": 3600}))

    def _q(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
            cur.execute(sql, params)
            return cur.fetchall()

    def _report(self):
        tag = uuid.uuid4().hex[:12]
        with self._as_app():
            r = self.her.post("/api/reports", json={
                "reporter_ref": f"key-{tag}@example.edu",
                "content_text": f"The fictional {tag} hall light is out."})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "admitted", r.text)
        return r.json()

    def test_her_page_her_appeals_page_and_every_refusal_carry_the_six(self):
        from packages.spine.api import receipt_door
        mine = self._report()
        with self._as_app():
            page = self.her.get(f"/r/{mine['receipt']}")
        self._bound()
        self._door_page(page, SIX, "her page")
        self.assertEqual(_loads(page.text).forms, 1, "her contest form")
        # an un-anchored appeal's own receipt opens its own page
        with self._as_app():
            bare = self.her.post("/api/reports", json={
                "reporter_ref": f"key-bare-{uuid.uuid4().hex[:8]}"
                                "@example.edu",
                "content_text": "Nobody told me Key Hall was shut.",
                "appeal": {"where": "Key Hall", "when": "Monday"}})
            self.assertEqual(bare.status_code, 200, bare.text)
            self.assertTrue(bare.json()["receipt"])
            own = self.her.get(f"/r/{bare.json()['receipt']}")
        self._door_page(own, SIX, "an un-anchored appeal's own page")
        self.assertEqual(_loads(own.text).forms, 0)
        # every refusal of the door: one answer, the six on it
        genuine = mine["receipt"]
        forged = genuine[:-1] + ("B" if genuine[-1] == "A" else "A")
        crossed = receipt_door.token(ELSEWHERE, mine["report_id"])
        refusals = {}
        with self._as_app():
            for name, receipt in (("unknown", NOWHERE), ("forged", forged),
                                  ("another campus's", crossed)):
                refusals[f"GET {name}"] = self.her.get(f"/r/{receipt}")
                refusals[f"POST {name}"] = self.her.post(
                    f"/r/{receipt}", data={"why": "A guess at a receipt."})
            with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": ELSEWHERE}):
                refusals["GET on another campus"] = self.her.get(
                    f"/r/{genuine}")
                refusals["POST on another campus"] = self.her.post(
                    f"/r/{genuine}", data={"why": "Not this campus's."})
            # `_appeal`'s refusal: an appeal whose receipt is not hers
            refusals["POST /api/reports"] = self.her.post(
                "/api/reports", json={"content_text": "This was wrong.",
                                      "appeal": {"receipt": NOWHERE}})
        for name, r in refusals.items():
            with self.subTest(refusal=name):
                self._door_page(r, SIX, name, status=404)
                self.assertEqual(r.text, receipt_door.refused_page())
        self.assertEqual([_answer(r) for r in refusals.values()],
                         [_answer(refusals["GET unknown"])] * len(refusals),
                         "the door's refusals differ: an oracle")

    def test_every_answer_to_a_contest_from_her_page_carries_the_six(self):
        from packages.spine.api import receipt_door
        from packages.spine.intake import damper
        mine = self._report()
        with self._as_app():
            filed = self.her.post(f"/r/{mine['receipt']}", data={
                "why": "Nobody came to fix the Key Hall lights."})
            # words the report door refuses: her page, 422, nothing written
            refused = self.her.post(f"/r/{mine['receipt']}",
                                    data={"why": ""})
        self._bound()
        self._door_page(filed, SIX, "her page after her contest")
        self.assertEqual(
            self._q("SELECT opened_by FROM spine.appeals WHERE tenant_id = "
                    "%s AND concerns->>'report_id' = %s", T1,
                    mine["report_id"]),
            [(f"reporter-of:{mine['report_id']}",)],
            "the contest from her page is not filed in her name")
        self._door_page(refused, SIX, "the 422", status=422)
        # an emergency: the deflection page, engaged (sealed) ...
        engaged = self._report()
        with self._as_app():
            alarm = self.her.post(f"/r/{engaged['receipt']}",
                                  data={"why": ALARM})
        self._door_page(alarm, SIX, "the deflection page, engaged")
        self.assertEqual(alarm.text, receipt_door.deflection_page(False))
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.event_staging WHERE "
                    "tenant_id = %s AND card_id = %s AND literal = "
                    "'redirect.deflection_sealed'", T1, engaged["card_id"]),
            [(1,)], "the engaged deflection was not sealed")
        # ... and queued, on a window with no room
        queued = self._report()
        with self._as_app(), mock.patch.dict(
                damper.ADMISSION, {"unverified_per_window": 0}):
            waits = self.her.post(f"/r/{queued['receipt']}",
                                  data={"why": ALARM})
        self._door_page(waits, SIX, "the deflection page, queued")
        self.assertEqual(waits.text, receipt_door.deflection_page(True))

    def test_the_outage_page_carries_the_six(self):
        from packages.spine.api import receipt_door
        mine = self._report()

        def down():
            raise psycopg.OperationalError("the fictional database is down")
        with mock.patch.object(self.api, "_conn", down), \
                self.assertLogs("packages.spine.api.app", level="WARNING"):
            read = self.her.get(f"/r/{mine['receipt']}")
            contest = self.her.post(f"/r/{mine['receipt']}",
                                    data={"why": "It is still dark."})
        for name, r in (("GET", read), ("POST", contest)):
            self._door_page(r, SIX, f"{name}'s outage page", status=503)
            self.assertEqual(r.text, receipt_door.unavailable_page())

    def test_the_ask_door_and_her_receipt_send_one_policy(self):
        mine = self._report()
        with self._as_app():
            receipt = self.her.get(f"/r/{mine['receipt']}")
        ask = self.her.get("/ask")
        self._door_page(ask, SIX, "the ask door's form")
        drop = {"content-length"}
        self.assertEqual(
            [h for h in sorted(ask.headers.multi_items()) if h[0] not in drop],
            [h for h in sorted(receipt.headers.multi_items())
             if h[0] not in drop],
            "the two doors send different policies")


# ── the ride-back ask ────────────────────────────────────────────────────
class TheRideBackAsk(_AppRole, tv.RideBack):
    """`/n/{token}`'s ride-back page and `POST /n/{token}/{word}`, from the
    link the fake SMS wire sent. The apparatus is `RideBack`'s; its
    witnesses are not collected here."""

    SLOTS = {"k1112": ("entr-rb-k1112", "Quince Hall west entrance",
                       "rb-k1112", "+12015550196")}
    locals().update(dict.fromkeys(
        name for name in vars(tv.RideBack) if name.startswith("test_")))

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        from packages.spine.api import app as api
        cls.api = api

    def test_her_ask_and_its_thanks_carry_the_six_and_her_No_reopens_the_work(
            self):
        from packages.spine import ride_back
        [c] = self._walk("k1112")
        r = self._approve(c["card"])
        self.assertEqual(r.status_code, 200, r.text)
        wire = self._wire()
        self._beat(wire)
        [body] = [b for to, b, _ref in wire.sent if to == c["phone"]]
        link = body.rsplit("\n", 1)[1]
        self.assertTrue(link.startswith(self._base() + "/n/"), body)
        path = link[len(self._base()):]
        token = path.rsplit("/", 1)[1]
        self.client.cookies.clear()
        miss = (404, NOTICE_MISS, _json_set(NOTICE_MISS))
        refusals = {}
        with self._as_app():
            page = self.client.get(path)
            # another campus's link: the same token, served elsewhere
            with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": ELSEWHERE}):
                refusals["GET on another campus"] = self.client.get(path)
                refusals["POST on another campus"] = self.client.post(
                    f"{path}/no")
            refusals["a word no button sends"] = self.client.post(
                f"{path}/maybe")
            no = self.client.post(f"{path}/no")
        self._bound()
        self._door_page(page, SIX, "her ask")
        read = _loads(page.text)
        self.assertEqual(sorted(read.targets),
                         sorted(f"/n/{token}/{word}"
                                for word in ride_back.BUTTONS),
                         "her buttons do not post to their own paths")
        self._door_page(no, SIX, "the thanks page")
        self.assertEqual(no.text, ride_back.thanks())
        self.assertEqual(self._tuple(c["card"])[:2], ("active", "in_progress"),
                         "her No did not reopen the work")
        with self._as_app():
            refusals["the spent link's GET"] = self.client.get(path)
            refusals["a second press"] = self.client.post(f"{path}/no")
            unknown = uuid.uuid4()
            refusals["an unknown token's GET"] = self.client.get(
                f"/n/{unknown}")
            refusals["an unknown token's POST"] = self.client.post(
                f"/n/{unknown}/no")
        for name, r in refusals.items():
            with self.subTest(refusal=name):
                self.assertEqual(_answer(r), miss, f"{name} is not main's")
        self.assertEqual(self._tuple(c["card"])[:2], ("active", "in_progress"))


# ── the opt-out, and the notice page beside it ───────────────────────────
class TheOptOut(_AppRole, unittest.TestCase):
    """`/stop-email/{token}` from the link the fake email wire sent, and
    the notice page from the link the fake SMS wire sent for the same
    notice. The send and its reads are `EmailStopLink`'s, borrowed by name;
    the campus is its own, built here the way `EmailStopLink` builds it:
    one Stop Hall per witness, two residents each."""

    BASE = tnp.EmailStopLink.BASE
    _send = tnp.EmailStopLink._send
    _link = tnp.EmailStopLink._link
    _stops = tnp.EmailStopLink._stops
    _email_row = tnp.EmailStopLink._email_row

    @classmethod
    def setUpClass(cls):
        from datetime import datetime, timedelta, timezone
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": db_util.DSN,
            "SPINE_TENANT_ID": T1,
            "SPINE_PAGE_BASE_URL": cls.BASE,
        })
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        from fastapi.testclient import TestClient

        from packages.spine.api import app as api
        cls.api = api
        cls.client = TestClient(api.app)
        cls.addClassCleanup(cls.client.close)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        now = tnp.NOW
        # `EmailStopLink`'s quiet window, six hours from now, so no notice
        # here is held for the night (Q-31/Q-32 are not this module's)
        quiet = (datetime.now(timezone.utc) + timedelta(hours=6)).strftime(
            "%H")
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("UPDATE spine.tenants SET timezone = 'UTC' "
                        "WHERE tenant_id = %s", (T1,))
            cur.execute("UPDATE spine.send_policy SET value = %s WHERE "
                        "policy_key = 'quiet_hours'",
                        (json.dumps({"start": f"{quiet}:00",
                                     "end": f"{quiet}:01"}),))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (116)',"
                "'2026-09-25','the key-link campus')", (tnp.RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, tnp.RELEASE, ontology,
                 '{"source":"synthetic fixture","ingestion_run":"1112"}'))
            for sfx in ("first", "only", "race"):
                space = f"space-stop-{sfx}"
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T1, tnp.RELEASE, ontology, space, f"Stop Hall {sfx}"))
                for who, phone in (("a", "+12015550150"),
                                   ("b", "+12015550151")):
                    ref = f"stop-{sfx}-{who}"
                    cur.execute(
                        "INSERT INTO spine.memberships (tenant_id, "
                        "member_ref, entity_ref, relation, valid_from, "
                        "source, as_of, mirrored_at) VALUES (%s,%s,%s,"
                        "'residence',%s,'sis.housing',%s,%s)",
                        (T1, ref, space, now - timedelta(days=30),
                         now - timedelta(hours=1), now))
                    for channel, endpoint in (("sms", phone),
                                              ("email",
                                               f"{ref}@example.edu")):
                        cur.execute(
                            "INSERT INTO spine.member_contacts (tenant_id, "
                            "member_ref, channel, endpoint, source, as_of, "
                            "mirrored_at) VALUES (%s,%s,%s,%s,"
                            "'sis.contacts',%s,%s)",
                            (T1, ref, channel, endpoint,
                             now - timedelta(hours=1), now))

    def test_both_opt_out_pages_carry_the_six_and_one_stop_is_written(self):
        from packages.spine.notify.send import email_stop_token
        a = "stop-first-a@example.edu"
        notice, _phones, mail = self._send("first", "urgent")
        link = self._link(mail, a)
        token = link.rsplit("/", 1)[1]
        before = self._stops()
        with self._as_app():
            opened = self.client.get(link)
        self._bound()
        self._door_page(opened, SIX, "the opt-out's page")
        self.assertEqual(_loads(opened.text).forms, 1)
        self.assertEqual(self._stops(), before, "opening the link wrote")
        forged = token[:60] + ("B" if token[60] == "A" else "A") + token[61:]
        crossed = email_stop_token(ELSEWHERE, self._email_row(notice, a))
        refusals = {}
        with self._as_app():
            for name, bad in (("forged", forged),
                              ("another campus's", crossed),
                              ("unknown", "not-a-token")):
                refusals[f"GET {name}"] = self.client.get(
                    f"/stop-email/{bad}")
                refusals[f"POST {name}"] = self.client.post(
                    f"/stop-email/{bad}")
            done = self.client.post(link)
            refusals["the spent link's POST"] = self.client.post(link)
            refusals["the spent link's GET"] = self.client.get(link)
        self._door_page(done, SIX, "the stopped page")
        self.assertEqual(_loads(done.text).forms, 0)
        self.assertEqual(
            self._stops() - before,
            {("email", a, True, f"email_link:{self._email_row(notice, a)}")},
            "the link wrote other than one email stop for that address")
        for name, r in refusals.items():
            with self.subTest(refusal=name):
                self.assertEqual(_answer(r), (404, STOP_REFUSED,
                                              _json_set(STOP_REFUSED)),
                                 f"{name} is not main's refusal")

    def test_the_notice_page_keeps_its_own_six(self):
        _notice, phones, _mail = self._send("only", "urgent")
        paths = sorted(re.search(r"/n/[0-9a-f-]{36}", b).group()
                       for _to, b, _ref in phones.sent)
        self.assertEqual(len(paths), 2, phones.sent)
        with self._as_app():
            page = self.client.get(paths[0])
        self._door_page(page, NOTICE_SIX, "the notice page")
        self.assertEqual(_loads(page.text).forms, 0,
                         "a form on a page whose policy allows none")

    def test_two_RACING_POSTs_the_winner_carries_the_six_the_loser_is_mains(
            self):
        """`EmailStopLink`'s forced interleaving, copied: a third writer
        holds an uncommitted live row for the same address, so both POSTs
        pass the check and both wait at the index; it rolls back, one POST
        inserts, and the other meets that insert at the index."""
        from fastapi.testclient import TestClient
        a = "stop-race-a@example.edu"
        _, _, mail = self._send("race", "urgent")
        link = self._link(mail, a)
        before, answers = self._stops(), []

        def post():
            answers.append(TestClient(self.api.app,
                                      raise_server_exceptions=False)
                           .post(link))

        third = psycopg.connect(db_util.DSN)   # one open transaction
        try:
            with third.cursor() as cur:
                cur.execute("INSERT INTO spine.channel_suppressions "
                            "(tenant_id, channel, endpoint, suppressed, "
                            "source, as_of) VALUES (%s,'email',%s,true,"
                            "'the third writer',now())", (T1, a))
            racers = [threading.Thread(target=post) for _ in range(2)]
            for racer in racers:
                racer.start()
            deadline = time.monotonic() + 30
            while True:
                with self.conn.cursor() as cur:
                    cur.execute("SELECT count(*) FROM pg_locks WHERE "
                                "locktype = 'transactionid' AND NOT granted")
                    if cur.fetchone()[0] == 2:
                        break
                self.assertLess(time.monotonic(), deadline,
                                "the two POSTs never both reached the index")
                time.sleep(0.05)
        finally:
            third.rollback()
            third.close()
        for racer in racers:
            racer.join(30)
        got = sorted(answers, key=lambda r: r.status_code)
        self.assertEqual([r.status_code for r in got], [200, 404])
        self._door_page(got[0], SIX, "the winner's page")
        self.assertEqual(_answer(got[1]),
                         (404, STOP_REFUSED, _json_set(STOP_REFUSED)),
                         "the loser's answer is not main's refusal")
        self.assertEqual(len(self._stops() - before), 1)


if __name__ == "__main__":
    unittest.main()
