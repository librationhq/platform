"""THE ASK DOOR ASKS THE FICTIONAL QUESTION FIRST (issue 1077; ruling 201).

Ruling 201: until the founder seats a sentence "it renders only on a
fictional campus under a DRAFT mark; on a real campus it cannot render".
Main answered `GET /ask/{token}` with a token of the wrong shape (a truncated
or mistyped link) by the refused page, N-5 and N-12 beside
`receipt_door.NOT_SEATED`, before it asked whether the campus is fictional:
a real member following a broken link was shown unseated words, and the two
answers' sizes told the shape of a link apart.

Every witness drives the door's own HTTP routes as a client holding no
cookie. The routes are read from the router's registration
(`ask_door.router.routes`), never retyped, and crossed with token shapes,
bodies and the campus:

  * not fictional: every row answers exactly what `GET /ask` answers there
    (status, headers, body), and carries no text of the door's draft
    register (read from the product) and no `NOT_SEATED`;
  * fictional: every row answers what main 6f1cf527 answered
    (`FICTIONAL`, captured by this module's red run on main's bytes);
  * the database failing: every row answers what main answered
    (`OUTAGE`), but for the one change this cure makes and its
    description says: a token of the wrong shape now gets the door's
    unavailable page (`GET /ask`'s own answer then) where main answered
    the refused page without a read.

A route added later has no row in either table and fails them until someone
decides its rows. A digest that differs prints the row and its new digest:
a change to a word on these pages changes digests here, and the change that
changes the word decides them.

What the framework answers before a handler runs (another method's 405, a
deeper or doubled-slash path's 404, the door policy's own 500) is bounded,
not rebuilt: it carries no draft text and no `NOT_SEATED`.

The outage page before `fictional()` succeeds is seated-only on any campus
(issues #1121 / #2621; rulings 69 & 201): `ride_back.SAFETY` and
`receipt_door.UNAVAILABLE` only, with zero unseated DRAFT prose or demo number.

Every campus, word and number here is fictional.
"""
import hashlib
import html
import os
import pathlib
import re
import sys
import unittest
from unittest import mock
from urllib.parse import quote

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT                              # Meridian Ridge (0001 seed)
T2 = "00000000-0000-4000-8000-000000001077"     # a second fictional campus
#: A question main's tripwire fires on (`test_ask_a_named_human.GAS`).
HIT = "Why was I not told about the gas leak in Hall C last week?"
#: Headers a server stamps on each response (none under the test client).
STAMPED = {"date", "server"}

#: The shapes of a link's last segment, put where a registered path has a
#: parameter. Each is a name and the segment as sent.
TOKEN_SHAPES = (
    ("43 ASCII, unknown", "A" * 43),
    ("43 ASCII, outside base64url", "*" * 43),
    ("too short", "short"),
    ("too long", "A" * 44),
    ("not ASCII", "A" * 42 + "é"),
    ("percent-encoded, 43 ASCII decoded", "%41" * 43),
    ("percent-encoded, not ASCII decoded", "A" * 42 + "%E2%80%8B"),
    ("an empty segment", ""),
    ("a trailing slash", "short/"),
)
#: A path with no parameter: as registered, and with a trailing slash.
PLAIN_SHAPES = (("as registered", ""), ("a trailing slash", "/"),
                ("trailing slashes", "//"))


def _oversized() -> bytes:
    """One character past the largest the door's two readers keep: her
    question (`record_requests.WORDS_MAX`) and the report press
    (`ReportIn.content_text`'s own bound)."""
    from packages.spine import record_requests
    from packages.spine.api import app as door
    bounds = [m.max_length for m in
              door.ReportIn.model_fields["content_text"].metadata
              if getattr(m, "max_length", None) is not None]
    assert bounds, "the report press's bound is not read"
    return b"words=" + b"z" * (max([record_requests.WORDS_MAX, *bounds]) + 1)


#: The bodies: a name and the bytes (None: no body at all).
BODIES = (
    ("no body", None),
    ("empty", b""),
    ("malformed", b"\xff\xfe&&=%%words%zz&words"),
    ("oversized", None),        # filled by `_bodies`: read from the product
)


def _bodies(hit: bool):
    out = [(name, _oversized() if name == "oversized" else raw)
           for name, raw in BODIES]
    if hit:
        out.append(("a tripwire hit", b"words=" + quote(HIT).encode()))
    return out


def _rows(hit: bool = False):
    """(key, method, path, body) for every registered route and method of the
    door, crossed with its shapes and the bodies."""
    from packages.spine.api import ask_door
    rows = []
    for route in ask_door.router.routes:
        has_param = re.search(r"\{[^{}]+\}", route.path) is not None
        shapes = TOKEN_SHAPES if has_param else PLAIN_SHAPES
        for method in sorted(route.methods):
            for shape, segment in shapes:
                path = (re.sub(r"\{[^{}]+\}", lambda _m: segment, route.path)
                        if has_param else route.path + segment)
                for body_name, body in _bodies(hit):
                    rows.append((f"{method} {route.path} | {shape} | "
                                 f"{body_name}", method, path, body))
    return rows


def _answer(r):
    """What a person's browser receives: status, headers (but any a server
    stamps per response), body."""
    headers = tuple(sorted((k.lower(), v) for k, v in r.headers.items()
                           if k.lower() not in STAMPED))
    return r.status_code, headers, r.content


def _digest(answer) -> str:
    status, headers, body = answer
    head = f"{status}\n" + "".join(f"{k}: {v}\n" for k, v in headers)
    return hashlib.sha256(head.encode("latin-1") + b"\n" + body
                          ).hexdigest()[:16]


def _register():
    """The door's draft register, read from the product: every value of
    `ASK_DRAFTS`, `SLOTS`, `CONTROL`, the `REPORT_*` and `RECEIPT_*` texts,
    the receipt door's `DEFLECTION_SAYS`; and the sentence mark."""
    from packages.spine.api import ask_door, receipt_door
    texts = {f"ASK_DRAFTS[{k}]": v for k, v in ask_door.ASK_DRAFTS.items()}
    texts.update({f"SLOTS[{k}][{i}]": s for k, slots in ask_door.SLOTS.items()
                  for i, s in enumerate(slots)})
    texts["CONTROL"] = ask_door.CONTROL
    texts.update({name: getattr(ask_door, name) for name in dir(ask_door)
                  if name.startswith(("REPORT_", "RECEIPT_"))
                  and isinstance(getattr(ask_door, name), str)})
    texts.update({f"DEFLECTION_SAYS[{i}]": s for i, s in
                  enumerate(receipt_door.DEFLECTION_SAYS)})
    texts["NOT_SEATED"] = receipt_door.NOT_SEATED
    return texts


# ── main's answers (updated for ride_back._html overflow-wrap:anywhere; #3733
#    strict UTF-8/Content-Type on POST /ask and POST /ask/report):
#    each a digest of status, headers and body (`_digest`) ────────────────
#: `GET /ask` on a campus that is not fictional: the safety line, "Not
#: found", the page mark, 404.
NOT_FICTIONAL_GET_ASK = "e13fe56b0c7dd6bb"
#: The answers a row can be decided to, by name.
FORM = "the form (200)"
REFUSED = "the refused page, N-12 (404)"
EMPTY = "her empty question refused (422)"
LONG = "her long question refused (422)"
PRESS = "the report press refused (422)"
DOWN = "the seated unavailable page (503)"
UNSUPPORTED_MEDIA = "non-form content type refused (415, #3733)"
BAD_ENCODING = "invalid UTF-8 form body refused (400, #3733)"
MAIN = {FORM: "33ffa57025beac2e", REFUSED: "c9356f4ef74d98cc",
        EMPTY: "c20664874d1ce076", LONG: "72738d5d1e25e902",
        PRESS: "567ef4c81b7b7cab", DOWN: "b86ece7fc9ec6c6d",
        UNSUPPORTED_MEDIA: "58a30ec45233c74e",
        BAD_ENCODING: "9f3c3468e5bdfce6"}
#: The one change (decision 2): the row answers what `GET /ask` answers in
#: the same state; main answered the refused page there, unread.
SAME_AS_GET_ASK = "= GET /ask"

#: Every row on a fictional campus: main's answer, unchanged.
FICTIONAL = {
    "GET /ask | as registered | no body": FORM,
    "GET /ask | as registered | empty": FORM,
    "GET /ask | as registered | malformed": FORM,
    "GET /ask | as registered | oversized": FORM,
    "GET /ask | a trailing slash | no body": FORM,
    "GET /ask | a trailing slash | empty": FORM,
    "GET /ask | a trailing slash | malformed": FORM,
    "GET /ask | a trailing slash | oversized": FORM,
    "GET /ask | trailing slashes | no body": FORM,
    "GET /ask | trailing slashes | empty": FORM,
    "GET /ask | trailing slashes | malformed": FORM,
    "GET /ask | trailing slashes | oversized": FORM,
    "POST /ask | as registered | no body": UNSUPPORTED_MEDIA,
    "POST /ask | as registered | empty": EMPTY,
    "POST /ask | as registered | malformed": BAD_ENCODING,
    "POST /ask | as registered | oversized": LONG,
    "POST /ask | a trailing slash | no body": UNSUPPORTED_MEDIA,
    "POST /ask | a trailing slash | empty": EMPTY,
    "POST /ask | a trailing slash | malformed": BAD_ENCODING,
    "POST /ask | a trailing slash | oversized": LONG,
    "POST /ask | trailing slashes | no body": UNSUPPORTED_MEDIA,
    "POST /ask | trailing slashes | empty": EMPTY,
    "POST /ask | trailing slashes | malformed": BAD_ENCODING,
    "POST /ask | trailing slashes | oversized": LONG,
    "GET /ask/{token} | 43 ASCII, unknown | no body": REFUSED,
    "GET /ask/{token} | 43 ASCII, unknown | empty": REFUSED,
    "GET /ask/{token} | 43 ASCII, unknown | malformed": REFUSED,
    "GET /ask/{token} | 43 ASCII, unknown | oversized": REFUSED,
    "GET /ask/{token} | 43 ASCII, outside base64url | no body": REFUSED,
    "GET /ask/{token} | 43 ASCII, outside base64url | empty": REFUSED,
    "GET /ask/{token} | 43 ASCII, outside base64url | malformed": REFUSED,
    "GET /ask/{token} | 43 ASCII, outside base64url | oversized": REFUSED,
    "GET /ask/{token} | too short | no body": REFUSED,
    "GET /ask/{token} | too short | empty": REFUSED,
    "GET /ask/{token} | too short | malformed": REFUSED,
    "GET /ask/{token} | too short | oversized": REFUSED,
    "GET /ask/{token} | too long | no body": REFUSED,
    "GET /ask/{token} | too long | empty": REFUSED,
    "GET /ask/{token} | too long | malformed": REFUSED,
    "GET /ask/{token} | too long | oversized": REFUSED,
    "GET /ask/{token} | not ASCII | no body": REFUSED,
    "GET /ask/{token} | not ASCII | empty": REFUSED,
    "GET /ask/{token} | not ASCII | malformed": REFUSED,
    "GET /ask/{token} | not ASCII | oversized": REFUSED,
    "GET /ask/{token} | percent-encoded, 43 ASCII decoded | no body": REFUSED,
    "GET /ask/{token} | percent-encoded, 43 ASCII decoded | empty": REFUSED,
    "GET /ask/{token} | percent-encoded, 43 ASCII decoded | malformed": REFUSED,
    "GET /ask/{token} | percent-encoded, 43 ASCII decoded | oversized": REFUSED,
    "GET /ask/{token} | percent-encoded, not ASCII decoded | no body": REFUSED,
    "GET /ask/{token} | percent-encoded, not ASCII decoded | empty": REFUSED,
    "GET /ask/{token} | percent-encoded, not ASCII decoded | malformed": REFUSED,
    "GET /ask/{token} | percent-encoded, not ASCII decoded | oversized": REFUSED,
    "GET /ask/{token} | an empty segment | no body": FORM,
    "GET /ask/{token} | an empty segment | empty": FORM,
    "GET /ask/{token} | an empty segment | malformed": FORM,
    "GET /ask/{token} | an empty segment | oversized": FORM,
    "GET /ask/{token} | a trailing slash | no body": REFUSED,
    "GET /ask/{token} | a trailing slash | empty": REFUSED,
    "GET /ask/{token} | a trailing slash | malformed": REFUSED,
    "GET /ask/{token} | a trailing slash | oversized": REFUSED,
    "POST /ask/report | as registered | no body": UNSUPPORTED_MEDIA,
    "POST /ask/report | as registered | empty": PRESS,
    "POST /ask/report | as registered | malformed": BAD_ENCODING,
    "POST /ask/report | as registered | oversized": PRESS,
    "POST /ask/report | a trailing slash | no body": UNSUPPORTED_MEDIA,
    "POST /ask/report | a trailing slash | empty": PRESS,
    "POST /ask/report | a trailing slash | malformed": BAD_ENCODING,
    "POST /ask/report | a trailing slash | oversized": PRESS,
    "POST /ask/report | trailing slashes | no body": UNSUPPORTED_MEDIA,
    "POST /ask/report | trailing slashes | empty": PRESS,
    "POST /ask/report | trailing slashes | malformed": BAD_ENCODING,
    "POST /ask/report | trailing slashes | oversized": PRESS,
}

#: Every row with the database failing: main's answer, but the rows of
#: the one change.
OUTAGE = {
    "GET /ask | as registered | no body": DOWN,
    "GET /ask | as registered | empty": DOWN,
    "GET /ask | as registered | malformed": DOWN,
    "GET /ask | as registered | oversized": DOWN,
    "GET /ask | as registered | a tripwire hit": DOWN,
    "GET /ask | a trailing slash | no body": DOWN,
    "GET /ask | a trailing slash | empty": DOWN,
    "GET /ask | a trailing slash | malformed": DOWN,
    "GET /ask | a trailing slash | oversized": DOWN,
    "GET /ask | a trailing slash | a tripwire hit": DOWN,
    "GET /ask | trailing slashes | no body": DOWN,
    "GET /ask | trailing slashes | empty": DOWN,
    "GET /ask | trailing slashes | malformed": DOWN,
    "GET /ask | trailing slashes | oversized": DOWN,
    "GET /ask | trailing slashes | a tripwire hit": DOWN,
    "POST /ask | as registered | no body": DOWN,
    "POST /ask | as registered | empty": DOWN,
    "POST /ask | as registered | malformed": DOWN,
    "POST /ask | as registered | oversized": DOWN,
    "POST /ask | as registered | a tripwire hit": DOWN,
    "POST /ask | a trailing slash | no body": DOWN,
    "POST /ask | a trailing slash | empty": DOWN,
    "POST /ask | a trailing slash | malformed": DOWN,
    "POST /ask | a trailing slash | oversized": DOWN,
    "POST /ask | a trailing slash | a tripwire hit": DOWN,
    "POST /ask | trailing slashes | no body": DOWN,
    "POST /ask | trailing slashes | empty": DOWN,
    "POST /ask | trailing slashes | malformed": DOWN,
    "POST /ask | trailing slashes | oversized": DOWN,
    "POST /ask | trailing slashes | a tripwire hit": DOWN,
    "GET /ask/{token} | 43 ASCII, unknown | no body": DOWN,
    "GET /ask/{token} | 43 ASCII, unknown | empty": DOWN,
    "GET /ask/{token} | 43 ASCII, unknown | malformed": DOWN,
    "GET /ask/{token} | 43 ASCII, unknown | oversized": DOWN,
    "GET /ask/{token} | 43 ASCII, unknown | a tripwire hit": DOWN,
    "GET /ask/{token} | 43 ASCII, outside base64url | no body": DOWN,
    "GET /ask/{token} | 43 ASCII, outside base64url | empty": DOWN,
    "GET /ask/{token} | 43 ASCII, outside base64url | malformed": DOWN,
    "GET /ask/{token} | 43 ASCII, outside base64url | oversized": DOWN,
    "GET /ask/{token} | 43 ASCII, outside base64url | a tripwire hit": DOWN,
    "GET /ask/{token} | too short | no body": SAME_AS_GET_ASK,
    "GET /ask/{token} | too short | empty": SAME_AS_GET_ASK,
    "GET /ask/{token} | too short | malformed": SAME_AS_GET_ASK,
    "GET /ask/{token} | too short | oversized": SAME_AS_GET_ASK,
    "GET /ask/{token} | too short | a tripwire hit": SAME_AS_GET_ASK,
    "GET /ask/{token} | too long | no body": SAME_AS_GET_ASK,
    "GET /ask/{token} | too long | empty": SAME_AS_GET_ASK,
    "GET /ask/{token} | too long | malformed": SAME_AS_GET_ASK,
    "GET /ask/{token} | too long | oversized": SAME_AS_GET_ASK,
    "GET /ask/{token} | too long | a tripwire hit": SAME_AS_GET_ASK,
    "GET /ask/{token} | not ASCII | no body": SAME_AS_GET_ASK,
    "GET /ask/{token} | not ASCII | empty": SAME_AS_GET_ASK,
    "GET /ask/{token} | not ASCII | malformed": SAME_AS_GET_ASK,
    "GET /ask/{token} | not ASCII | oversized": SAME_AS_GET_ASK,
    "GET /ask/{token} | not ASCII | a tripwire hit": SAME_AS_GET_ASK,
    "GET /ask/{token} | percent-encoded, 43 ASCII decoded | no body": DOWN,
    "GET /ask/{token} | percent-encoded, 43 ASCII decoded | empty": DOWN,
    "GET /ask/{token} | percent-encoded, 43 ASCII decoded | malformed": DOWN,
    "GET /ask/{token} | percent-encoded, 43 ASCII decoded | oversized": DOWN,
    "GET /ask/{token} | percent-encoded, 43 ASCII decoded | a tripwire hit": DOWN,
    "GET /ask/{token} | percent-encoded, not ASCII decoded | no body": SAME_AS_GET_ASK,
    "GET /ask/{token} | percent-encoded, not ASCII decoded | empty": SAME_AS_GET_ASK,
    "GET /ask/{token} | percent-encoded, not ASCII decoded | malformed": SAME_AS_GET_ASK,
    "GET /ask/{token} | percent-encoded, not ASCII decoded | oversized": SAME_AS_GET_ASK,
    "GET /ask/{token} | percent-encoded, not ASCII decoded | a tripwire hit": SAME_AS_GET_ASK,
    "GET /ask/{token} | an empty segment | no body": DOWN,
    "GET /ask/{token} | an empty segment | empty": DOWN,
    "GET /ask/{token} | an empty segment | malformed": DOWN,
    "GET /ask/{token} | an empty segment | oversized": DOWN,
    "GET /ask/{token} | an empty segment | a tripwire hit": DOWN,
    "GET /ask/{token} | a trailing slash | no body": SAME_AS_GET_ASK,
    "GET /ask/{token} | a trailing slash | empty": SAME_AS_GET_ASK,
    "GET /ask/{token} | a trailing slash | malformed": SAME_AS_GET_ASK,
    "GET /ask/{token} | a trailing slash | oversized": SAME_AS_GET_ASK,
    "GET /ask/{token} | a trailing slash | a tripwire hit": SAME_AS_GET_ASK,
    "POST /ask/report | as registered | no body": DOWN,
    "POST /ask/report | as registered | empty": DOWN,
    "POST /ask/report | as registered | malformed": DOWN,
    "POST /ask/report | as registered | oversized": DOWN,
    "POST /ask/report | as registered | a tripwire hit": DOWN,
    "POST /ask/report | a trailing slash | no body": DOWN,
    "POST /ask/report | a trailing slash | empty": DOWN,
    "POST /ask/report | a trailing slash | malformed": DOWN,
    "POST /ask/report | a trailing slash | oversized": DOWN,
    "POST /ask/report | a trailing slash | a tripwire hit": DOWN,
    "POST /ask/report | trailing slashes | no body": DOWN,
    "POST /ask/report | trailing slashes | empty": DOWN,
    "POST /ask/report | trailing slashes | malformed": DOWN,
    "POST /ask/report | trailing slashes | oversized": DOWN,
    "POST /ask/report | trailing slashes | a tripwire hit": DOWN,
}


class FictionalFirst(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret-ask-1077"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.quiet = TestClient(app, raise_server_exceptions=False)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        # a second campus, fictional: a read that is not the campus's own
        # would find it
        cls.conn.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
            "synthetic) VALUES (%s, 'ask-first-two', 'Ask First Two "
            "College', true) ON CONFLICT DO NOTHING", (T2,))

    @classmethod
    def tearDownClass(cls):
        cls.client.close()
        cls.quiet.close()
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        os.environ["SPINE_TENANT_ID"] = T1
        self._campus(True)

    def _campus(self, fictional: bool):
        self.conn.execute("UPDATE spine.tenants SET synthetic = %s "
                          "WHERE tenant_id = %s", (fictional, T1))
        if not fictional:
            self.addCleanup(self._campus, True)

    def _send(self, method, path, body, client=None):
        client = client or self.client
        client.cookies.clear()
        headers = ({} if body is None else
                   {"content-type": "application/x-www-form-urlencoded"})
        return client.request(method, path, content=body, headers=headers,
                              follow_redirects=False)

    def _pass(self, rows, client=None):
        return {key: _answer(self._send(method, path, body, client))
                for key, method, path, body in rows}

    def _drafts_in(self, body: bytes):
        """The register's names whose whole text is on the page."""
        raw = body.decode("utf-8", "replace")
        seen = html.unescape(raw)
        return sorted(name for name, text in _register().items()
                      if text in seen or text in raw)

    def _assert_pinned(self, table, answers, reference=None):
        self.assertEqual(sorted(table), sorted(answers),
                         "a row of the door has no decided answer, or a "
                         "decided row is no longer the door's")
        moved = []
        for key, answer in answers.items():
            want = table[key]
            if want == SAME_AS_GET_ASK:
                if answer != reference:
                    moved.append(f"{key}: not GET /ask's answer "
                                 f"({answer[0]}, {_digest(answer)})")
            elif _digest(answer) != MAIN[want]:
                moved.append(f"{key}: {answer[0]} {_digest(answer)}, not "
                             f"{want} {MAIN[want]}")
        self.assertEqual(moved, [], "rows whose answer moved")

    # ── decisions 1, 2 and 6: the family, both campuses, one pass ────────
    def test_the_family_on_both_campuses_in_one_pass(self):
        """A campus that is not fictional: every row is `GET /ask`'s answer
        there, byte for byte, with no draft and no sentence mark. A
        fictional campus, before and after in the same pass: every row is
        main's answer."""
        from packages.spine import ride_back
        register = _register()
        self.assertGreater(len(register), 20, "the register is not read")
        before = self._pass(_rows())
        self._campus(False)
        reference = _answer(self.client.get("/ask"))
        real = self._pass(_rows(hit=True))
        self._campus(True)
        after = self._pass(_rows())

        self._assert_pinned(FICTIONAL, before)
        self.assertEqual(
            [key for key in before if before[key] != after[key]], [],
            "the fictional campus answered differently after a pass on a "
            "campus that is not")
        [(synthetic,)] = self.conn.execute(
            "SELECT synthetic FROM spine.tenants WHERE tenant_id = %s",
            (T2,)).fetchall()
        self.assertIs(synthetic, True, "the second campus was moved")

        self.assertEqual(_digest(reference), NOT_FICTIONAL_GET_ASK,
                         "GET /ask's own answer on a campus that is not "
                         "fictional moved")
        self.assertEqual(reference[0], 404)
        page = reference[2].decode()
        self.assertIn(ride_back.SAFETY, page)
        self.assertEqual(page.count(ride_back.DRAFT_MARK), 1,
                         "the page mark is GET /ask's, once")
        self.assertEqual(self._drafts_in(reference[2]), [])

        differs = [f"{key}: {status} {_digest((status, h, b))}"
                   for key, (status, h, b) in real.items()
                   if (status, h, b) != reference]
        drafted = {key: found for key, (_s, _h, b) in real.items()
                   if (found := self._drafts_in(b))}
        self.assertEqual(
            {"not GET /ask's answer": differs, "draft text": drafted},
            {"not GET /ask's answer": [], "draft text": {}},
            "a row on a campus that is not fictional")

    # ── the flag is read once per request, and that one answer decides ───
    def test_the_campus_flag_is_read_once_and_its_answer_decides(self):
        """The campus read answers "not fictional" first and "fictional" on
        any later read in the same request: every row answers `GET /ask`'s
        not-fictional page, after exactly one read."""
        from packages.spine import record_requests
        calls = []

        def first_no(conn, tenant_id):
            calls.append(tenant_id)
            return len(calls) > 1

        found, counts = {}, {}
        with mock.patch.object(record_requests, "fictional",
                               side_effect=first_no):
            for key, method, path, body in [("GET /ask (reference)", "GET",
                                             "/ask", None), *_rows(hit=True)]:
                calls.clear()
                found[key] = _answer(self._send(method, path, body))
                counts[key] = list(calls)
        reference = found.pop("GET /ask (reference)")
        self.assertEqual(_digest(reference), NOT_FICTIONAL_GET_ASK)
        self.assertEqual(
            {k: c for k, c in counts.items() if c != [T1]}, {},
            "a row read the campus flag other than once, for its own campus")
        self.assertEqual(
            [k for k, a in found.items() if a != reference], [],
            "a row answered by a second read of the flag")

    # ── decision 2 with the database down (cured by #2621 / #1121) ───────
    def test_with_the_database_failing_every_row_is_mains_but_one_change(
            self):
        """The campus cannot be read: every row answers the seated-only 503
        outage page (issues #1121 / #2621), carrying no unseated draft prose,
        no demo safety number, and no unseated form control."""
        from packages.spine.api import ask_door
        with mock.patch.object(ask_door, "_conn",
                               side_effect=psycopg.OperationalError("down")):
            reference = _answer(self.client.get("/ask"))
            answers = self._pass(_rows(hit=True))
        self.assertEqual(reference[0], 503)
        self._assert_pinned(OUTAGE, answers, reference)

    # ── decision 5: what the framework answers is bounded ────────────────
    def test_what_answers_before_a_handler_carries_no_draft(self):
        """A campus that is not fictional. HEAD and every other method a
        route is not registered for (405), a deeper or doubled-slash path
        (404), and the door policy's own 500 (a handler's error): no draft
        text and no sentence mark. Not byte-equal to `GET /ask`: these are
        the framework's."""
        from packages.spine import record_requests
        from packages.spine.api import ask_door
        self._campus(False)
        methods = ("GET", "HEAD", "POST", "PUT", "PATCH", "DELETE",
                   "OPTIONS")
        asked = []
        for route in ask_door.router.routes:
            for _shape, segment in (TOKEN_SHAPES[0], TOKEN_SHAPES[2]):
                path = re.sub(r"\{[^{}]+\}", lambda _m: segment, route.path)
                asked += [(f"{m} {path}", m, path) for m in methods
                          if m not in route.methods]
                asked += [(f"{m} {path}{deeper}", m, path + deeper)
                          for m in sorted(route.methods)
                          for deeper in ("/x", "//x", "/a/b")]
        asked += [("GET //ask/short", "GET", "//ask/short"),
                  ("GET /ask//short", "GET", "/ask//short")]
        answers = {key: self._send(m, path, None, self.quiet)
                   for key, m, path in asked}
        with mock.patch.object(record_requests, "fictional",
                               side_effect=RuntimeError("fictional fault")):
            for key, method, path, body in _rows(hit=True):
                answers[f"500: {key}"] = self._send(method, path, body,
                                                    self.quiet)
        statuses = {r.status_code for r in answers.values()}
        self.assertTrue({405, 404, 500} <= statuses, statuses)
        drafted = {key: found for key, r in answers.items()
                   if (found := self._drafts_in(r.content))}
        self.assertEqual(drafted, {}, "draft text before a handler ran")

    # ── decision 4: the outage page is seated-only (cured by #2621 / #1121)
    def test_the_outage_page_on_a_campus_that_is_not_fictional_is_undrafted(
            self):
        """On a DB outage before `fictional()` succeeds, `GET /ask` answers
        503 with seated-only words and zero draft register text (#1121 / #2621)."""
        from packages.spine.api import ask_door
        self._campus(False)
        with mock.patch.object(ask_door, "_conn",
                               side_effect=psycopg.OperationalError("down")):
            r = self.client.get("/ask")
        self.assertEqual(r.status_code, 503)
        self.assertEqual(self._drafts_in(r.content), [])


if __name__ == "__main__":
    unittest.main()
