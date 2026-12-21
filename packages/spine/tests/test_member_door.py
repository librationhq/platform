"""MB-1 · THE RECEIPT'S DOOR — a receipt opens that one report's status and
nothing else (the founder's ruling 144 of 2026-09-30,
`exchange/RULINGS_2026-09-30.md`).

**WRITTEN BEFORE THE DOOR** (maker 4766, the witness maker of investigator
4732's PLAN-V2 §5, as door 4740's re-check and the hand's adjudication of its
advisories settle it). Each test names the failure it refuses, and each was
red at the base (r17 `d3c31be4`) at the assertion its docstring names.

**WHAT THE WITNESSES HOLD THE BUILDER TO** — `packages/spine/api/receipt_door.py`,
imported here as `door`, inside each test after its first assertion:
  * `token(tenant_id, report_id)`, the 43-character capability, and
    `read(receipt, tenant_id)`, its report id or None, opening no connection
    (PLAN-V2 §1.2);
  * `TITLE`, `REFUSED` and `UNAVAILABLE`, the hand's words under ruling 100,
    and `REENTERED_TRIAGE`, moved from `api/app.py`;
  * `NOT_SEATED`, ruling 69's mark on each sentence he has not seated;
  * `SEATED`: key → his seated sentence (`exchange/SEATED_SENTENCES_2026-09-24.md`
    §3, byte for byte, slots unfilled) for `received`, `routed`, `done`,
    `closed_verified`, `closed_unverified`, and `not_campus` (its first
    sentence);
  * `DRAFTS`: key → the hand's draft, for every key a state maps to — the
    fallback where a seated sentence's slots cannot fill, the only words
    where none is seated, and the second paragraph of `not_campus`;
  * `NO_NEED_TO_REPORT_AGAIN` (D11) and `ANYONE_WITH_THE_LINK` (D12);
  * `BASE_KEY` and `RESOLVE_KEY`, total over `Base` and `Resolve`;
and, in `api/app.py`, `GET /r/{receipt}` in `GET /api/reports/{report_id}`'s
place and `ReportOut.receipt`.

**THE PAGE AS A PERSON READS IT** (`_page_texts`, journey 1's reader): the
standing safety line, the title, what the page says of her report (a seated
sentence bare, a draft followed by its mark), "You do not need to report it
again." where the plan shows it, "Anyone with this link…", and the page's
"DRAFT, not locked".

**WHAT THIS CANNOT DO.** No test here reads a page in a browser or with
assistive technology (ruling 141's auditor); none drives a real campus — the
one that is not fictional is this campus with its flag turned off (M4); the
seated received sentence's place-filled branch (S:50) has no witness, because
no lawful path this tree walks puts a routing seal on a card still in triage.
"""
import base64
import json
import os
import pathlib
import string
import unittest
import uuid
from datetime import datetime, timezone
from unittest import mock

import psycopg
from fastapi.testclient import TestClient

from packages.spine import ride_back, worker
from packages.spine.api import session
from packages.spine.notify import send
from packages.spine.statespec import model
from packages.spine.tests import db_util
from packages.spine.tests import test_living_loop as living
from packages.spine.tests.test_journey_1_member_reports import (
    _page_headers, _page_html, _page_texts)
from packages.spine.tests.test_readability_floor import _sentences

T1 = db_util.TENANT
SEATED_FILE = (pathlib.Path(__file__).resolve().parents[3] / "exchange"
               / "SEATED_SENTENCES_2026-09-24.md")
#: The hand's refusal (PLAN-V2 §3), written out here because M2's first
#: assertion runs before the door's module exists.
REFUSED = ("This link does not open a report here. Check that the whole link "
           "was copied. To tell the campus about a problem, make a new "
           "report.")
#: A receipt-shaped string no key signed: it decodes and re-encodes to
#: itself, so only the MAC refuses it.
NOWHERE = "/r/" + "A" * 43
#: The base64url alphabet, in its own order.
ALPHABET = string.ascii_uppercase + string.ascii_lowercase + string.digits + "-_"


def _page(*said):
    """Her status page as she reads it: the standing safety line, the title,
    what it says of her report, and the page's mark."""
    from packages.spine.api import receipt_door as door
    return [ride_back.SAFETY, door.TITLE, *said, ride_back.DRAFT_MARK]


def _drafted(words):
    """A sentence the founder has not seated, marked so (ruling 69)."""
    from packages.spine.api import receipt_door as door
    return f"{words} {door.NOT_SEATED}"


def _slug():
    return "second-" + uuid.uuid4().hex.translate(
        str.maketrans("0123456789", "ghijklmnop"))


class MemberDoor(unittest.TestCase):
    # The living loop's campus, beats, ceremonies and authority, reused whole
    # (journey 1's pattern). M1 sorts first and is the only test that beats.
    _beat = living.LivingLoop._beat
    _understanding = living.LivingLoop._understanding
    _notice_of = living.LivingLoop._notice_of
    _work_orders_of = living.LivingLoop._work_orders_of
    _tuple_of = living.LivingLoop._tuple_of
    _sign_in = living.LivingLoop._sign_in
    _authority = living.LivingLoop._authority
    _one_authority = living.LivingLoop._one_authority
    _close_the_circuit = living.LivingLoop._close_the_circuit

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        living.prepare_living_campus(cls)
        from packages.spine.api import app as api
        cls.api = api
        # Her status is read by a client that turns a server error into its
        # 500 rather than raising it, so a broken door is an assertion here.
        cls.reader = TestClient(api.app, raise_server_exceptions=False)

    @classmethod
    def tearDownClass(cls):
        cls.reader.close()
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        self._close_the_circuit()
        self.roles = []
        self._page_absent = {}

    # ── her acts, and the reads a witness may make ──────────────────────
    def _file(self, words):
        """She reports on the web; her receipt, card and report."""
        r = self.client.post("/api/reports", json={
            "reporter_ref": "wren@example.edu", "content_text": words})
        self.assertEqual(r.status_code, 200, r.text)
        body = r.json()
        self.assertEqual(body["disposition"], "admitted", r.text)
        self.assertIsNotNone(body.get("receipt"),
                             "the web receipt carries no key to her report's "
                             "status (the receipt's door, ruling 144)")
        # Bind mandatory raw exclusions to this exact TestClient POST.
        reporter = json.loads(r.request.content)["reporter_ref"]
        self._page_absent[body["receipt"]] = (
            body["receipt"], body["card_id"], body["report_id"],
            reporter, words, T1, living.SEAT, living.DESK, living.HALL)
        return body["receipt"], body["card_id"], body["report_id"]

    def _staged(self, tenant_id):
        with self.conn.transaction(), self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, true)", (tenant_id,))
            cur.execute("SELECT staging_id::text, to_jsonb(s) "
                        "FROM spine.event_staging s WHERE tenant_id = %s", (tenant_id,))
            return dict(cur.fetchall())

    def _as_app(self):
        """The route's connection as the deploy's restricted role
        (`test_deflection_channel`'s pattern): RLS binds it."""
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        conn.execute("SET ROLE spine_app")
        self.roles.append(conn.execute("SELECT current_user").fetchone()[0])
        return conn

    def _get(self, path, client=None, as_app=False, tenant_id=T1):
        """One GET, its HTML headers and its exact staging effect."""
        before, opened = self._staged(tenant_id), len(self.roles)
        if as_app:
            with mock.patch.object(self.api, "_conn", self._as_app):
                r = (client or self.reader).get(path)
            self.assertGreater(len(self.roles), opened,
                               "the status read opened no connection through "
                               "the route's own, so no role bound it")
        else:
            r = (client or self.reader).get(path)
        after = self._staged(tenant_id)
        self.assertEqual({key: after.get(key) for key in before}, before,
                         "reading her status page changed an existing staging row")
        added = [after[key] for key in after.keys() - before.keys()]
        if r.status_code == 200:
            self.assertEqual(len(added), 1, "a served status has one access record")
            [row] = added
            self.assertEqual((row["literal"], row["card_id"], row["folded"]),
                             ("access.member_view", None, False))
            payload = dict(row["payload"])
            self.assertEqual(datetime.fromisoformat(payload.pop("at")).tzinfo, timezone.utc)
            report = self.api.receipt_door.read(path.removeprefix("/r/"), tenant_id)
            self.assertIsNotNone(report)
            self.assertEqual(payload, {
                "scope": "receipt_door",
                "route": "GET /r/{receipt}",
                "purpose": "the reporter reads her own status",
                "seat": None,
                "subjects": {"report": [report]},
                "count": 1,
                "_actor": {"type": "system_job", "ref": "receipt_door"},
            })
        else:
            self.assertEqual(added, [], "a refused or unavailable status staged a row")
        self.assertTrue(r.headers["content-type"].startswith("text/html"),
                        r.headers)
        self.assertEqual({k: r.headers.get(k) for k in self.api._PAGE_HEADERS},
                         self.api._PAGE_HEADERS)
        return r

    def _says(self, receipt, texts, when, absent=(), **kw):
        r = self._get(f"/r/{receipt}", **kw)
        self.assertEqual((r.status_code, _page_texts(r.text)), (200, texts),
                         f"her status page {when} does not say where her "
                         "report is in its paragraph/heading words")
        self.assertIn(receipt, self._page_absent,
                      "the page has no raw non-disclosure fixture")
        for word in (*self._page_absent[receipt], *absent):
            self.assertNotIn(word, r.text, f"her status page {when} shows "
                                           f"{word!r}")
        # MB-1 round 2 (door 5088's B1): the whole page, byte for byte, and
        # its whole header set — another report's id, an id in another
        # spelling or an id in a header is refused, not only the values the
        # fixture names.
        self.assertEqual(r.text, _page_html(texts),
                         f"her status page {when} carries bytes beyond its "
                         "words")
        self.assertEqual(sorted(r.headers.multi_items()),
                         _page_headers(self.api, _page_html(texts)),
                         f"her status page {when} carries a header beyond "
                         "its own")
        return r

    def _move(self, card, base, resolve="none", prior_terminal=None):
        """A starting fixture: the card's tuple, written directly
        (`test_disposition_preflight`'s precedent); a fresh card has no
        audience, notice or overlay, so 0003's CHECKs and 0126's hold admit
        each move."""
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.cards SET base = %s, resolve = %s, "
                        "prior_terminal = %s WHERE tenant_id = %s "
                        "AND card_id = %s",
                        (base, resolve, prior_terminal, T1, card))
            self.assertEqual(cur.rowcount, 1)

    def _routed(self, card, owner_ref, reached):
        """A starting fixture: the routing seal, as the route organ stages
        it (`route/apply.py`: `owner_ref` and `reached`)."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.event_staging (tenant_id, card_id, "
                        "literal, payload) VALUES (%s, %s, 'route.resolved', "
                        "%s)", (T1, card, json.dumps(
                            {"owner_ref": owner_ref, "reached": reached})))

    def _fictional_again(self):
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.tenants SET synthetic = true "
                        "WHERE tenant_id = %s", (T1,))

    # ── M1 ──────────────────────────────────────────────────────────────
    def test_a_MEMBER_holds_her_RECEIPT_from_REPORT_to_CLOSE(self):
        """M1 — the end to end. **Refuses:** a member who cannot follow her
        report through its states with the receipt she was given, or a
        deploy on the restricted role that cannot read it. One report walks
        the living loop from her POST to `resolved` (the living loop's
        `_to_the_gate`, inlined, then the terminal beat under the pinned
        authority); at each step her page, read as `spine_app`, has the
        expected paragraph/heading text, stages exactly one card-free access
        record, and excludes the known raw fixture data. The last page reads
        byte for byte the same again and on another client. **First red at the base:** `_file`'s
        `assertIsNotNone` — the POST carries no receipt."""
        from packages.spine.workorder.contract import PollResult
        from packages.spine.workorder.store import record_poll

        words = ("The east corridor of Loop Hall lost power and the exit "
                 "signs are dark.")
        receipt, card, report = self._file(words)
        from packages.spine.api import receipt_door as door
        still = _drafted(door.NO_NEED_TO_REPORT_AGAIN)
        private = _drafted(door.ANYONE_WITH_THE_LINK)
        hall = lambda s: s.replace("{place}", "Loop Hall")  # noqa: E731
        absent = (report, card, "wren@example.edu", words, "east corridor",
                  living.DESK, living.SEAT, living.HALL)

        def says(texts, when):
            return self._says(receipt, texts, when, absent, as_app=True)

        says(_page(_drafted(door.DRAFTS["received"]), still, private),
             "before any beat")
        self.assertEqual(self._beat(wire=living.FakeWire())["errors"], {})
        says(_page(hall(door.SEATED["routed"]).replace(
                 "{owner role}", "Loop Facilities"), still, private),
             "once the worker routed it")

        # ── TO THE GATE (`test_living_loop._to_the_gate`, its assertions
        # riding along): sign, beat, resolve, assign, ack, the work closed,
        # the clock answered, the work attested.
        notice, _ = self._notice_of(card)
        self._sign_in()
        digest = next(
            n["rendering_hash"]
            for n in self.client.get(
                f"/api/console/cards/{card}/notices").json()["notices"]
            if n["notice_id"] == notice
        )
        self.assertEqual(self.client.post(
            f"/api/console/notices/{notice}/approve",
            json={"reason": "the east corridor must be told",
                  "rendering_hash": digest}).status_code,
            200)
        self.assertEqual(self._beat(wire=living.FakeWire())["errors"], {})
        ended = self.client.post(
            f"/api/console/notices/{notice}/resolve",
            json={"reason": "power is back and the exit signs are lit"})
        self.assertEqual(ended.status_code, 200, ended.text)
        assigned = self.client.post(f"/api/console/cards/{card}/assign",
                                    json={"assignee_ref": living.SEAT,
                                          "ack_minutes": 30})
        self.assertEqual(assigned.status_code, 200, assigned.text)
        acked = self.client.post(
            f"/api/console/assignments/"
            f"{assigned.json()['assignment_id']}/acknowledge", json={})
        self.assertEqual(acked.status_code, 200, acked.text)
        [(wo_id, _, _)] = self._work_orders_of(card)
        record_poll(self.conn, tenant_id=T1, wo_id=wo_id,
                    result=PollResult(their_ref=wo_id, status="closed"))
        done = _page(hall(door.SEATED["done"]), private)
        says(done, "once the work was recorded done")
        for task in self.client.get("/api/console/stale").json()["tasks"]:
            if task["card_id"] == card:
                answered = self.client.post(
                    f"/api/console/stale/{task['task_id']}/resolve",
                    json={"reason": "assigned and acknowledged at the seat"})
                self.assertEqual(answered.status_code, 200, answered.text)
        attested = self.client.post(
            f"/api/console/cards/{card}/attest-verification",
            json={"reason_code":
                  "effect_requires_instrumented_or_regulated_test",
                  "evidence": "the corridor panel was load-tested; every "
                              "exit sign reads lit on battery and mains",
                  "override_reason": "no sample send exists yet; the fix "
                                     "is proven on the panel, not by asking"})
        self.assertEqual(attested.status_code, 200, attested.text)
        with self.conn.cursor() as cur:
            cur.execute("SELECT status FROM spine.audiences WHERE "
                        "tenant_id = %s AND card_id = %s", (T1, card))
            self.assertEqual({s for (s,) in cur.fetchall()}, {"served"})
            cur.execute("SELECT state FROM spine.notices WHERE "
                        "tenant_id = %s AND card_id = %s", (T1, card))
            self.assertEqual({s for (s,) in cur.fetchall()},
                             {"notice_resolved"})
            cur.execute("UPDATE spine.cards SET protect = 'protect_complete' "
                        "WHERE tenant_id = %s AND card_id = %s "
                        "AND protect <> 'protect_complete'", (T1, card))
        self.assertEqual(self._tuple_of(card),
                         ("active", "verified_resolved", "protect_complete"))
        says(done, "once the work was attested (D-6: done until the proof)")

        # ── THE ENDING: the terminal organ, under the pinned authority.
        sign, ca, _ = self._authority()
        self._one_authority(sign)
        out = worker.beat(self.conn, tenant_id=T1, adapter=living.FakeWire(),
                          sign=sign, trusted_ca_pem=ca, now=living.NOW)
        self.assertEqual(out["errors"], {})
        self.assertEqual(out["terminal"],
                         {"resolved": 1, "returned": 0, "held": []})
        last = says(_page(hall(door.SEATED["closed_verified"]), private),
                    "once the fix was proven")
        again = self._get(f"/r/{receipt}", as_app=True)
        other = TestClient(self.api.app, raise_server_exceptions=False)
        self.addCleanup(other.close)
        elsewhere = self._get(f"/r/{receipt}", client=other, as_app=True)
        self.assertEqual((again.content, elsewhere.content),
                         (last.content, last.content),
                         "her status page read differently a second time, or "
                         "on another client")
        self.assertEqual(set(self.roles), {"spine_app"})

    # ── M2 ──────────────────────────────────────────────────────────────
    def test_every_BAD_RECEIPT_gets_ONE_flat_page_and_opens_NO_connection(
            self):
        """M2 — **refuses:** a door whose refusal varies with the cause (a
        guessed, flipped, forged, another campus's, another key's or
        another capability's link, a bare report or card id) and so tells a
        holder which it is, or that asks the database before the MAC holds.
        Every such link gets the hand's one page, byte for byte, and opens
        no connection; a valid MAC over no report gets the same bytes after
        asking. **First red at the base:** the first assertion — `/r/x`
        answers `{"detail":"Not Found"}` (the SPA shell where `web/dist`
        exists)."""
        first = self.reader.get("/r/x")
        self.assertEqual(
            (first.status_code, _page_texts(first.text)),
            (404, [ride_back.SAFETY, "Report status", REFUSED,
                   ride_back.DRAFT_MARK]),
            "a link that opens nothing did not get the hand's one refusal "
            "page")
        receipt, card, report = self._file(
            "The Loop Hall north stair light flickers all night.")
        from packages.spine.api import receipt_door as door
        self.assertEqual(door.read(receipt, T1), report,
                         "her own receipt does not read back as her report")
        self.assertEqual(len(receipt), 43)
        with mock.patch.dict(os.environ,
                             SPINE_SESSION_SECRET="another-fictional-secret"):
            other_key = door.token(T1, report)

        def flipped(p):
            c = ALPHABET[(ALPHABET.index(receipt[p]) + 1) % 64]
            return receipt[:p] + c + receipt[p + 1:]

        refused = [flipped(p) for p in range(43)] + [
            base64.urlsafe_b64encode(uuid.UUID(report).bytes + bytes(16))
            .rstrip(b"=").decode(),                       # a zeroed MAC
            door.token(str(uuid.uuid4()), report),        # another campus
            other_key,                                    # another key
            report, card,                                 # bare ids
            send.email_stop_token(T1, uuid.uuid4()),      # another capability
            session.mint_token(str(uuid.uuid4()), T1),    # an operator's
            receipt + "=",
        ]
        asked = []

        def no_connection():
            asked.append(1)
            raise AssertionError("a bad link asked the database")

        with mock.patch.object(self.api, "_conn", no_connection):
            for bad in refused:
                r = self._get(f"/r/{bad}")
                self.assertEqual((r.status_code, r.content),
                                 (404, first.content),
                                 f"a bad link ({bad!r}) was not refused with "
                                 "the one page")
        self.assertEqual(asked, [], "a link no key signed opened a "
                                    "connection before it was refused")
        spellings = [(p, c) for p in range(43) for c in ALPHABET + "+/="
                     if c != receipt[p]
                     and door.read(receipt[:p] + c + receipt[p + 1:], T1)]
        self.assertEqual(spellings, [],
                         "a second spelling of her receipt (or a flipped one) "
                         "still reads")

        real, opened = self.api._conn, []

        def counted():
            opened.append(1)
            return real()

        with mock.patch.object(self.api, "_conn", counted):
            nothing = self._get(f"/r/{door.token(T1, uuid.uuid4())}")
        self.assertEqual((nothing.status_code, nothing.content),
                         (404, first.content),
                         "a signed link over no report was not refused with "
                         "the one page")
        self.assertTrue(opened, "a signed link over no report never asked "
                                "the database")

    # ── M4 ──────────────────────────────────────────────────────────────
    def test_a_REAL_campus_gets_NO_draft_words(self):
        """M4 (SR-5) — **refuses:** a draft reaching a campus that is not
        fictional. Her receipt opens on the fictional campus; with the
        campus's flag turned off (`test_governed_handoff_races`'s
        precedent, restored after), the same receipt gets the refusal page,
        no draft word, and a new report gets no receipt. **First red at the
        base:** `_file`'s `assertIsNotNone`."""
        receipt, _, _ = self._file(
            "The Loop Hall laundry room door will not latch.")
        from packages.spine.api import receipt_door as door
        self.assertEqual(self._get(f"/r/{receipt}").status_code, 200)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.tenants SET synthetic = false "
                        "WHERE tenant_id = %s", (T1,))
        self.addCleanup(self._fictional_again)
        closed = self._get(f"/r/{receipt}")
        nowhere = self._get(NOWHERE)
        self.assertEqual((closed.status_code, closed.content),
                         (404, nowhere.content),
                         "a campus that is not fictional opened her status")
        drafts = [door.NOT_SEATED, door.NO_NEED_TO_REPORT_AGAIN,
                  door.ANYONE_WITH_THE_LINK, *door.DRAFTS.values()]
        self.assertEqual([d for d in drafts if d in closed.text], [],
                         "a draft reached a campus that is not fictional")
        later = self.client.post("/api/reports", json={
            "reporter_ref": "wren@example.edu",
            "content_text": "The Loop Hall laundry dryer smells of burning."})
        self.assertEqual(later.status_code, 200, later.text)
        self.assertIn("receipt", later.json())
        self.assertIsNone(later.json()["receipt"],
                          "a campus that is not fictional minted a receipt")

    # ── M5 ──────────────────────────────────────────────────────────────
    def test_the_STATE_TABLE_says_each_state_in_its_own_words(self):
        """M5 — **refuses:** a state said in another state's words, an
        owner's raw reference printed, a label unescaped, or another
        campus's report opened by this campus's key. Each case files a
        report and writes its starting tuple directly (a fresh card: no
        audience, notice or overlay), then checks paragraph/heading text
        and mandatory raw fixture exclusions on the page. The
        second campus is written with the tenant setting at that campus
        and restored after (door 4740's A3), and read on the bypassing
        default role, where only the statement's own scoping keeps it out
        (A7). **First red at the base:** `_file`'s `assertIsNotNone`."""
        receipt, card, _ = self._file(
            "The Loop Hall fire door on the second floor is propped open.")
        from packages.spine.api import receipt_door as door
        still = _drafted(door.NO_NEED_TO_REPORT_AGAIN)
        private = _drafted(door.ANYONE_WITH_THE_LINK)
        self._move(card, "routing_exception")
        self._says(receipt, _page(_drafted(door.DRAFTS["unrouted"]), still,
                                  private), "with no owner found")

        receipt, card, _ = self._file(
            "The Loop Hall kitchen tap will not stop running.")
        self._move(card, "active", "owner_assigned")
        self._routed(card, living.SEAT, [living.HALL])
        self._says(receipt, _page(_drafted(door.DRAFTS["routed"]), still,
                                  private),
                   "routed to an owner no role names", absent=(living.SEAT,))

        receipt, card, _ = self._file(
            "The Loop Hall mailroom scale reads the wrong weight.")
        self._move(card, "active", "work_done")
        self._says(receipt, _page(_drafted(door.DRAFTS["done"]), private),
                   "done, with no place to name")

        receipt, card, _ = self._file(
            "The Loop Hall music room piano pedal is broken.")
        self._move(card, "closed_unverified", "closed_unverified")
        self._says(receipt, _page(_drafted(door.DRAFTS["closed_unverified"]),
                                  private), "closed unverified")

        receipt, card, _ = self._file(
            "A street lamp outside the campus gate is out.")
        self._move(card, "closed_not_campus")
        self._says(receipt, _page(door.SEATED["not_campus"],
                                  _drafted(door.DRAFTS["not_campus"]),
                                  private),
                   "turned away",
                   absent=("ask for it to be looked at again",))

        receipt, card, _ = self._file(
            "The Loop Hall study room window will not close.")
        self._move(card, "reopened_for_correction",
                   prior_terminal="closed_not_campus")
        self._says(receipt, _page(_drafted(door.DRAFTS["reopened"]), still,
                                  private), "opened again")

        # MB-1 round 2 (door 5087's A3): the returned state — back in
        # triage because the not-campus verdict was the error — read here
        # too, byte for byte; until now only journey 1's ⑥b read it.
        receipt, card, _ = self._file(
            "The Loop Hall reading room lamp flickers.")
        self._move(card, "triaged")
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.event_staging (tenant_id, card_id, "
                        "literal, payload) VALUES (%s, %s, "
                        "'card.reterminalized', %s)",
                        (T1, card, json.dumps({"verdict_error": True})))
        self._says(receipt, _page(door.REENTERED_TRIAGE, private),
                   "back in triage after a verdict error")

        receipt, card, _ = self._file(
            "The Loop Hall bike rack has a loose bolt.")
        self._move(card, "merged")
        # door 4740's A1: a merged report reads as a state this page cannot
        # say, never as a join that tells her another report exists.
        self._says(receipt, _page(_drafted(door.DRAFTS["unknown"]), private),
                   "merged into another card")

        receipt, card, _ = self._file(
            "The Loop Hall vending machine keeps coins.")
        self._move(card, "active")
        self._says(receipt, _page(_drafted(door.DRAFTS["unknown"]), private),
                   "at a tuple no row of the table maps")

        # ── ESCAPING (A17): a place whose label carries markup.
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES (%s,%s,%s,"
                "'space-loop-wing','space','Loop <Wing> & Annex',"
                "'asserted_fact','{\"source_document\":\"plan.pdf\"}')",
                (T1, living.RELEASE, self.ontology))
        receipt, card, _ = self._file(
            "The Loop Wing annex hallway light is out.")
        self._move(card, "active", "owner_assigned")
        self._routed(card, living.DESK, ["space-loop-wing"])
        r = self._says(receipt, _page(
            door.SEATED["routed"].replace("{place}", "Loop <Wing> & Annex")
            .replace("{owner role}", "Loop Facilities"), still, private),
            "about a place whose label carries markup",
            absent=("space-loop-wing",))
        self.assertNotIn("<Wing>", r.text, "a label reached the page as markup")
        self.assertIn("&lt;Wing&gt; &amp; Annex", r.text)

        # ── TWO CAMPUSES (A7): this campus's key over another's report.
        t2 = str(uuid.uuid4())
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t2,))
            try:
                cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                            "display_name, synthetic) VALUES (%s, %s, "
                            "'Fictional Second Campus', true)", (t2, _slug()))
                cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                            "RETURNING card_id", (t2,))
                t2_card = cur.fetchone()[0]
                cur.execute(
                    "INSERT INTO spine.reports (tenant_id, card_id, "
                    "source_channel, verification_tier, content_text, "
                    "provenance, intake_priority) VALUES (%s, %s, "
                    "'member_web', 'unverified', 'A fictional second "
                    "campus report.', '{}', 'normal') RETURNING report_id",
                    (t2, t2_card))
                t2_report = str(cur.fetchone()[0])
            finally:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T1,))
        second_receipt = door.token(t2, t2_report)
        self._page_absent[second_receipt] = (
            second_receipt, str(t2_card), t2_report, t2,
            "A fictional second campus report.")
        first_campus = self._staged(T1)
        with mock.patch.dict(os.environ, SPINE_TENANT_ID=t2):
            self._says(second_receipt,
                       _page(_drafted(door.DRAFTS["received"]), still,
                             private),
                       "on its own campus (the second campus fixture exists)",
                       tenant_id=t2)
        self.assertEqual(self._staged(T1), first_campus,
                         "reading the second campus changed staging on the first")
        crossed = self._get(f"/r/{door.token(T1, t2_report)}")
        nowhere = self._get(NOWHERE)
        self.assertEqual((crossed.status_code, crossed.content),
                         (404, nowhere.content),
                         "this campus's key opened another campus's report")

    # ── M7 ──────────────────────────────────────────────────────────────
    def test_the_door_says_so_when_the_DATABASE_cannot_answer(self):
        """M7 — **refuses:** an outage that reads as a refusal or a crash,
        or a log line that carries her receipt or her report. With the
        database down, her valid receipt gets the hand's outage page (503)
        and one warning that names neither. **First red at the base:**
        `_file`'s `assertIsNotNone`."""
        receipt, card, report = self._file(
            "The Loop Hall elevator stops between floors.")
        from packages.spine.api import receipt_door as door

        def down():
            raise psycopg.OperationalError("the fictional database is down")

        with mock.patch.object(self.api, "_conn", down), \
                self.assertLogs(level="WARNING") as logs:
            r = self._get(f"/r/{receipt}")
        self.assertEqual((r.status_code, _page_texts(r.text)),
                         (503, _page(door.UNAVAILABLE)),
                         "an outage did not say so, in the hand's words")
        said = "\n".join(logs.output)
        for kept in (receipt, report, card):
            self.assertNotIn(kept, said, "the outage's log line carries her "
                                         "receipt or her report")


class MemberDoorWords(unittest.TestCase):
    """M6 — no database."""

    def test_the_WORDS_are_TOTAL_SEATED_and_SHORT(self):
        """M6 — **refuses:** a state with no words, a seated sentence not
        byte-equal to his, a draft not marked with ruling 69's words, or a
        sentence over the floor's 20 words (AC-7), in any constant the door
        can print. **First red at the base:** ERROR at the import —
        `ImportError: cannot import name 'receipt_door' from
        'packages.spine.api'`."""
        from packages.spine.api import receipt_door as door
        self.assertEqual(set(door.BASE_KEY), {b.value for b in model.Base})
        self.assertEqual(set(door.RESOLVE_KEY),
                         {r.value for r in model.Resolve})
        keys = {k for k in [*door.BASE_KEY.values(),
                            *door.RESOLVE_KEY.values()] if k is not None}
        self.assertEqual(sorted(keys - set(door.DRAFTS)), [],
                         "a state maps to a key with no words")
        self.assertEqual(door.NOT_SEATED, "DRAFT — not seated")
        seated = SEATED_FILE.read_text(encoding="utf-8")
        self.assertEqual([s for s in door.SEATED.values() if s not in seated],
                         [], "a seated sentence is not his, byte for byte")
        said = [door.TITLE, door.REFUSED, door.UNAVAILABLE,
                door.REENTERED_TRIAGE, door.NO_NEED_TO_REPORT_AGAIN,
                door.ANYONE_WITH_THE_LINK, *door.SEATED.values(),
                *door.DRAFTS.values()]
        # 2026-10-12 (the appeals' round 5b, ruling 252): the door prints a
        # contest's words too (`appeal.receipt`), so they are its constants
        from packages.spine import appeal
        said += [appeal.HELD, appeal.UNHELD,
                 *(appeal.ANSWERED.format(outcome=o)
                   for o in appeal.OUTCOME_WORDS.values())]
        # 2026-10-13 (round 7, ruling 263): and each outcome's why-not
        # sentence, one per outcome the organ names
        self.assertEqual(set(appeal.WHY_NOT), set(appeal.OUTCOMES),
                         "an outcome has no why-not sentence, or one too many")
        said += list(appeal.WHY_NOT.values())
        # round 7 (ruling 261): the receipt page's contest form and D12's
        # first words, which an appeal's own page keeps
        said += [door.ANYONE_WITH_THE_APPEAL_LINK, door.CONTEST_LABEL,
                 door.CONTEST_BUTTON]
        # round 8 (doors 5063 and 5064, B1): the deflection page's words
        said += [door.DEFLECTION_HEADING, *door.DEFLECTION_SAYS,
                 door.CONTEST_RECEIVED, door.CONTEST_QUEUED]
        # 2026-11-22 (issue #624): with more than one contest, the list's
        # name, and each entry's label as it opens that entry's first
        # sentence (`_contest_list`: the label, then HELD or UNHELD)
        said += [door.CONTEST_LIST,
                 *(door.CONTEST_ENTRY.format(n=1) + " " + opening
                   for opening in (appeal.HELD, appeal.UNHELD))]
        self.assertEqual([s for w in said for s in _sentences(w)
                          if len(s.split()) > 20], [],
                         "a sentence the door can print is over 20 words")


if __name__ == "__main__":
    unittest.main()
