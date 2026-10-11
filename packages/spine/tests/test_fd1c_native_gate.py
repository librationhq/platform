"""FD1c — reporting without JavaScript, witnessed through the app's own routes.

**THE PROPERTY.** A person whose scripts never load opens `GET /report`, gets
a form that is plain HTML, sends their words with an ordinary form POST and
is shown a receipt that says only what the system knows. These witnesses
drive the real `packages.spine.api.app` through FastAPI's test client against
real PostgreSQL (this worker's own container, `db_util.start_db()`), with the
app's own submission function (`damper.submit_report`) behind the form.

**THE TRAP THE CLIENT MUST AVOID.** The attempt cookie is `Secure` and its
path is the attempt's own (`/report/attempts/<id>/`), so the client speaks
https, and every POST carries an `Origin` equal to the bound campus origin,
as a browser's form POST does. A client on `http://testserver` would never
send the cookie back and every form would read as refused.

**THE BINDING.** The app binds the native front door at startup, and only
for a campus whose `spine.tenants.synthetic` is true (0001). The test runs
the app's startup by entering a `TestClient` as a context manager. The
binding is process-wide state, so `_serve` forgets it first (a test-only
reset of the one `AUTHORITY` object) and the class forgets it on the way out.

**NOT HERE, AND WHY.** These are not browser or assistive-technology runs:
the scripts-off rendering half of family 1, family 11 (keyboard and screen
reader) and family 13 (adverse source builds) need a real browser, and the
gate has none. Families 2, 3, 5, 8, 9 and 10 (erasure, restore and key
rotation, canonical vectors, queue lineage, legacy and poison drains,
bounds) are not witnessed by this module, except three slices: legacy and
queued drains with the web authority stopped or restarted, one contradicted
queue lineage met inside a submission and by the worker, and the issued
clock as the bound on abandoned attempts. A "dropped response" below is a
response the client never reads; a real dropped connection needs a live
server.

Fictional data only: example.edu, 555-01xx, 911.
"""
import html.parser
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT  # Meridian Ridge, the synthetic campus 0001 seeds
#: A fictional campus whose row is NOT marked synthetic: what a real campus
#: looks like to the binding.
T_REAL = "00000000-0000-4000-8000-0000000000f1"
ORIGIN = "https://meridian-ridge.example.edu"
COOKIE = "__Secure-member_attempt"
MAIN = "<main id='member-main'>"  # where a page's own sentences begin
STORY = ("The ramp at the east entrance of Loop Hall is blocked by a fallen "
         "sign; a wheelchair cannot get in.")
CONTACT = "member@example.edu"
ADVERSE = "<script>alert('fictional')</script>&\"' \U0001f9ed"
#: The lead above the words a dead attempt's POST gives back in a fresh
#: form, and the lead of the 503 page that shows them read-only when no form
#: can open (the hand's wording, doors 4941 A2/A3 and 4942).
RESCUE = ("Your draft could not be sent from that page. If you already have a "
          "receipt for it, it was received. Otherwise your words are below, "
          "unsent: check them and send again.")
RESCUE_CLOSED = ("Your draft could not be sent from that page, and a new form "
                 "cannot open right now. If you already have a receipt for it, "
                 "it was received. Otherwise your words are below, unsent: copy "
                 "them somewhere safe and send them later from the report page.")
#: The sentence both leads carry, because neither page can always know
#: whether an earlier send landed (door 4941 r2 A1).
RECEIVED = "If you already have a receipt for it, it was received."


class Page(html.parser.HTMLParser):
    """The served markup, read as markup: forms, controls and their values,
    labels, links and every script element."""

    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.forms, self.controls, self.labels = [], {}, {}
        self.textareas, self.readonly = set(), []
        self.links, self.scripts, self.text = [], 0, []
        self._textarea = self._label = None
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "form":
            self.forms.append(a)
        if tag == "textarea" and "readonly" in a:
            self.readonly.append("")
            self._textarea = len(self.readonly) - 1
        elif tag in ("input", "textarea") and a.get("name"):
            self.controls[a["name"]] = a.get("value", "")
            if tag == "textarea":
                self.textareas.add(a["name"])
                self._textarea = a["name"]
        if tag == "label":
            self._label = a.get("for", "")
            self.labels[self._label] = ""
        if tag == "a" and "href" in a:
            self.links.append(a["href"])
        if tag == "script":
            self.scripts += 1

    def handle_data(self, data):
        self.text.append(data)
        if isinstance(self._textarea, int):
            self.readonly[self._textarea] += data
        elif self._textarea is not None:
            self.controls[self._textarea] += data
        if self._label is not None:
            self.labels[self._label] += data

    def handle_endtag(self, tag):
        if tag == "textarea":
            self._textarea = None
        if tag == "label":
            self._label = None


class NativeFrontDoor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Door 4898's A8: a class cleanup runs even when setUpClass raises
        # (tearDownClass does not), and it is registered before anything
        # here can raise, so neither the origin nor the binding can reach a
        # later module's TestClient in the same process.
        cls.addClassCleanup(cls._restore)
        os.environ["SPINE_MEMBER_WEB_ORIGIN"] = ORIGIN
        # Door 4915's A4, likewise: the container (registered first, so a
        # start that fails half-way is removed too) and the connection.
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        from fastapi.testclient import TestClient

        from packages.spine.api import app as api
        from packages.spine.intake import web_attempts as attempts
        cls.TestClient, cls.api, cls.attempts = TestClient, api, attempts
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, 'northfield', "
                "'Northfield College (fictional, not synthetic)', false)",
                (T_REAL,))
        cls.client = TestClient(api.app, base_url=ORIGIN)
        cls._serve(T1)

    @classmethod
    def _restore(cls):
        if hasattr(cls, "attempts"):
            cls._forget()
        os.environ.pop("SPINE_MEMBER_WEB_ORIGIN", None)
        assert "SPINE_MEMBER_WEB_ORIGIN" not in os.environ and not (
            hasattr(cls, "api") and cls.api._member_web_context), (
            "FD1c's origin or binding outlived its class")

    @classmethod
    def _forget(cls):
        # Test-only: the binding lives on the one AUTHORITY object that the
        # damper's drain hooks also use, so it is reset in place, never
        # replaced.
        cls.attempts.AUTHORITY.__init__()
        cls.api._member_web_context = None

    @classmethod
    def _serve(cls, tenant):
        """Run the app's startup with `tenant` as its campus."""
        cls._forget()
        os.environ["SPINE_TENANT_ID"] = tenant
        try:
            with cls.TestClient(cls.api.app):
                pass
        finally:
            os.environ["SPINE_TENANT_ID"] = T1

    # ── helpers ──────────────────────────────────────────────────────────
    def _issue(self, client=None):
        """GET /report, then the form it redirects to. Returns the attempt."""
        client = client or self.client
        entry = client.get("/report", follow_redirects=False)
        self.assertEqual(entry.status_code, 303, entry.text[:300])
        form_path = entry.headers["location"]
        prefix, suffix = "/report/attempts/", "/form"
        self.assertTrue(form_path.startswith(prefix)
                        and form_path.endswith(suffix), form_path)
        attempt = form_path[len(prefix):-len(suffix)]
        form = client.get(form_path, follow_redirects=False)
        self.assertEqual(form.status_code, 200, form.text[:300])
        page = Page(form.text)
        secret = client.cookies.get(COOKIE, path=f"/report/attempts/{attempt}/")
        self.assertTrue(secret, "the client did not keep the attempt cookie")
        return {"id": attempt, "set_cookie": entry.headers["set-cookie"],
                "secret": secret,
                "form": form, "page": page, "csrf": page.controls["csrf_token"],
                "action": f"/report/attempts/{attempt}/submissions",
                "receipt": f"/report/attempts/{attempt}/receipt"}

    def _post(self, a, story=None, contact=CONTACT, occurred="",
              client=None):
        """The browser's form POST: urlencoded, with the campus Origin.

        The default words differ per attempt: the damper queues the third
        identical body inside a minute (`BURST["identical_tolerance"]`), and
        these witnesses are about the form, not the burst law."""
        if story is None:
            story = f"{STORY} (attempt {a['id'][:8]})"
        return (client or self.client).post(
            a["action"], data={"csrf_token": a["csrf"], "content_text": story,
                               "reporter_ref": contact, "occurred_at": occurred},
            headers={"origin": ORIGIN}, follow_redirects=False)

    def _counts(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT (SELECT count(*) FROM spine.reports "
                        "WHERE tenant_id = %s), (SELECT count(*) FROM "
                        "spine.cards WHERE tenant_id = %s)", (T1, T1))
            return cur.fetchone()

    def _row(self, attempt):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT state, initial_disposition, initial_report_id, "
                "source_clock_id FROM spine.member_web_attempts "
                "WHERE tenant_id = %s AND attempt_id = %s", (T1, attempt))
            return cur.fetchone()

    # ── the binding: a synthetic campus only ─────────────────────────────
    def test_only_a_synthetic_campus_is_served(self):
        try:
            self._serve(T_REAL)
            self.assertIsNone(self.api._member_web_context,
                              "a campus not marked synthetic was bound")
            refused = self.client.get("/report", follow_redirects=False)
            self.assertEqual(refused.status_code, 503)
            self.assertNotIn("location", refused.headers)
            self.assertNotIn("set-cookie", refused.headers)
            page = Page(refused.text)
            self.assertEqual(page.forms, [], "a refused campus got a form")
            self.assertIn("Reporting or receipt access is unavailable.",
                          " ".join(page.text))
            with self.conn.cursor() as cur:
                cur.execute("SELECT count(*) FROM spine.member_web_attempts "
                            "WHERE tenant_id = %s", (T_REAL,))
                self.assertEqual(cur.fetchone()[0], 0,
                                 "a refused campus issued an attempt")
        finally:
            self._serve(T1)
        self.assertIsNotNone(self.api._member_web_context,
                             "the synthetic campus was not bound at startup")
        self.assertEqual(self.api._member_web_context.tenant_id, T1)
        a = self._issue()
        self.assertEqual(self._row(a["id"])[0], "ISSUED")

    # ── family 1: a report without scripts is received, once ────────────
    def test_family_1_a_form_post_is_received_once(self):
        reports, cards = self._counts()
        a = self._issue()
        cookie = a["set_cookie"].lower()
        for part in ("secure", "httponly", "samesite=lax",
                     f"path=/report/attempts/{a['id']}/"):
            self.assertIn(part, cookie)
        page = a["page"]
        self.assertEqual(page.scripts, 0, "the form needs a script")
        self.assertEqual([(f.get("method"), f.get("action"))
                          for f in page.forms], [("post", a["action"])])
        self.assertEqual(set(page.controls), {"csrf_token", "content_text",
                                              "reporter_ref", "occurred_at"})
        self.assertIn("content_text", page.textareas)
        for name in ("content_text", "reporter_ref", "occurred_at"):
            self.assertTrue(page.labels.get(name, "").strip(),
                            f"{name} has no label")
        self.assertTrue(a["csrf"], "the form carries no anti-forgery token")

        sent = self._post(a)
        self.assertEqual(sent.status_code, 303, sent.text[:300])
        self.assertEqual(sent.headers["location"], a["receipt"])
        receipt = self.client.get(a["receipt"], follow_redirects=False)
        self.assertEqual(receipt.status_code, 200)
        self.assertIn("The report was initially admitted.", receipt.text)

        state, disposition, report_id, _ = self._row(a["id"])
        self.assertEqual((state, disposition), ("COMMITTED", "admitted"))
        self.assertEqual(self._counts(), (reports + 1, cards + 1))
        with self.conn.cursor() as cur:
            cur.execute("SELECT source_channel, verification_tier FROM "
                        "spine.reports WHERE tenant_id = %s AND report_id = %s",
                        (T1, report_id))
            self.assertEqual(cur.fetchone(), ("member_web", "unverified"))

    # ── family 7: a resend is one report; a changed body is refused ─────
    def test_family_7_a_resend_is_one_report_and_a_change_is_refused(self):
        from unittest import mock
        reports, _ = self._counts()
        a = self._issue()
        with mock.patch.object(self.api, "submit_report",
                               wraps=self.api.submit_report) as producer:
            self._post(a)  # its response is never read: "dropped"
            receipt = self.client.get(a["receipt"], follow_redirects=False)
            self.assertEqual(receipt.status_code, 200)
            self.assertIn("The report was initially admitted.", receipt.text)
            again = self._post(a)
            self.assertEqual((again.status_code, again.headers.get("location")),
                             (303, a["receipt"]))
            changed_words = "A different fictional report: the lift is out."
            changed = self._post(a, story=changed_words)
            self.assertEqual(producer.call_count, 1,
                             "the submission function ran more than once")
        self.assertEqual(changed.status_code, 409, changed.text[:300])
        page = Page(changed.text)
        self.assertEqual(page.forms, [], "a committed attempt reopened a form")
        self.assertIn(changed_words, page.readonly,
                      "the changed words are not shown read-only")
        self.assertIn(a["receipt"], page.links)
        self.assertEqual(self._counts()[0], reports + 1)

    def test_family_7_a_fault_after_commit_still_shows_the_receipt(self):
        reports, _ = self._counts()
        a = self._issue()
        real_close = psycopg.Connection.close

        def close_then_fail(conn):
            real_close(conn)
            raise OSError("fictional fault after the commit")

        from unittest import mock
        with mock.patch.object(psycopg.Connection, "close", close_then_fail):
            sent = self._post(a)
        self.assertEqual((sent.status_code, sent.headers.get("location")),
                         (303, a["receipt"]),
                         "a fault after the commit hid the receipt")
        self.assertEqual(self._row(a["id"])[0], "COMMITTED")
        self.assertEqual(self._counts()[0], reports + 1)

    # ── family 4: each attempt carries its own cookie ───────────────────
    def test_family_4_each_attempt_has_its_own_cookie(self):
        a, b = self._issue(), self._issue()
        self.assertNotEqual(a["id"], b["id"])
        self.assertNotEqual(a["secret"], b["secret"])
        self.assertNotEqual(a["csrf"], b["csrf"])
        for x in (a, b):
            self.assertIn(f"path=/report/attempts/{x['id']}/",
                          x["set_cookie"].lower())
        held = {c.path for c in self.client.cookies.jar if c.name == COOKIE}
        self.assertLessEqual({f"/report/attempts/{a['id']}/",
                              f"/report/attempts/{b['id']}/"}, held,
                             "the second attempt replaced the first's cookie")
        stranger = self.TestClient(self.api.app, base_url=ORIGIN)
        crossed = stranger.get(f"/report/attempts/{b['id']}/form",
                               headers={"cookie": f"{COOKIE}={a['secret']}"},
                               follow_redirects=False)
        self.assertEqual(crossed.status_code, 503)
        self.assertEqual(Page(crossed.text).forms, [])
        own = stranger.get(f"/report/attempts/{b['id']}/form",
                           headers={"cookie": f"{COOKIE}={b['secret']}"},
                           follow_redirects=False)
        self.assertEqual(own.status_code, 200)

    # ── family 6: a correction keeps the person's words, escaped ────────
    def test_family_6_a_correction_refills_the_words_escaped(self):
        reports, cards = self._counts()
        a = self._issue()
        empty = self._post(a, story="", contact=ADVERSE)
        self.assertEqual(empty.status_code, 422, empty.text[:300])
        page = Page(empty.text)
        self.assertEqual(page.controls["reporter_ref"], ADVERSE)
        self.assertEqual(page.controls["csrf_token"], a["csrf"])
        self.assertIn("Correct these fields", " ".join(page.text))
        self.assertNotIn("<script>alert(", empty.text)
        self.assertIn("&lt;script&gt;", empty.text)

        dated = self._post(a, story=ADVERSE, occurred="not-a-date")
        self.assertEqual(dated.status_code, 422)
        page = Page(dated.text)
        self.assertEqual((page.controls["content_text"],
                          page.controls["occurred_at"]), (ADVERSE, "not-a-date"))
        self.assertNotIn("<script>alert(", dated.text)

        # Over the 20,000-character bound the words are NOT echoed (FD1c's
        # design: an oversized value cannot be refilled); the page says so
        # and keeps the other fields.
        long = self._post(a, story="x" * 20001)
        self.assertEqual(long.status_code, 422)
        page = Page(long.text)
        self.assertEqual(page.controls["content_text"], "")
        self.assertEqual(page.controls["reporter_ref"], CONTACT)
        self.assertIn("Unsupported or oversized values cannot be echoed.",
                      " ".join(page.text))

        self.assertEqual(self._row(a["id"])[0], "ISSUED")
        self.assertEqual(self._counts(), (reports, cards),
                         "a correction stored a report")
        fixed = self._post(a)
        self.assertEqual((fixed.status_code, fixed.headers.get("location")),
                         (303, a["receipt"]))
        self.assertEqual(self._counts(), (reports + 1, cards + 1))

    # ── family 12: a receipt says only what it can confirm ──────────────
    def test_family_12_a_receipt_confirms_nothing_it_cannot(self):
        import uuid
        missing_id = str(uuid.uuid4())
        missing = self.client.get(f"/report/attempts/{missing_id}/receipt",
                                  follow_redirects=False)
        self.assertEqual(missing.status_code, 503)
        self.assertIn("Receipt cannot be confirmed", missing.text)
        self.assertNotIn(missing_id, missing.text)

        a, b = self._issue(), self._issue()
        self.assertEqual(self._post(a).status_code, 303)
        stranger = self.TestClient(self.api.app, base_url=ORIGIN)
        crossed = stranger.get(a["receipt"],
                               headers={"cookie": f"{COOKIE}={b['secret']}"},
                               follow_redirects=False)
        self.assertEqual((crossed.status_code, crossed.text),
                         (missing.status_code, missing.text),
                         "another attempt's receipt answers differently from "
                         "a missing one")

        _, _, report_id, source_clock = self._row(a["id"])
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.retention_clocks SET state = 'paused' "
                        "WHERE tenant_id = %s AND clock_id = %s",
                        (T1, source_clock))
        try:
            held = self.client.get(a["receipt"], follow_redirects=False)
        finally:
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.retention_clocks SET state = "
                            "'running' WHERE tenant_id = %s AND clock_id = %s",
                            (T1, source_clock))
        self.assertEqual(held.status_code, 200)
        self.assertIn("The report was initially admitted.", held.text)
        self.assertIn("The current resolution cannot be confirmed.", held.text)
        for private in (str(report_id), STORY, CONTACT, a["secret"]):
            self.assertNotIn(private, held.text)

    # ── the words: both numbers and the facilities line on every page, and
    #    every sentence beside the DRAFT mark (ruling 201) ────────────────
    def test_every_native_page_carries_the_numbers_and_the_mark(self):
        import uuid
        a, b = self._issue(), self._issue()
        pages = {
            # Under the native prefix: `/emergency-help` is the member
            # SPA's own route (web/src/router.tsx), which this must not
            # shadow (door 4898's B3; test_health_seam's deep links).
            "help": self.client.get("/report/emergency-help"),
            "form": a["form"],
            "422": self._post(b, story=""),
            "503": self.client.get(f"/report/attempts/{uuid.uuid4()}/receipt",
                                   follow_redirects=False),
        }
        self.assertEqual(self._post(a).status_code, 303)
        pages["receipt"] = self.client.get(a["receipt"], follow_redirects=False)
        pages["409"] = self._post(a, story="Fictional changed words.")
        for name, response in pages.items():
            with self.subTest(page=name):
                self.assertEqual(response.status_code,
                                 {"help": 200, "form": 200, "422": 422,
                                  "503": 503, "receipt": 200, "409": 409}[name])
                header, _, main = response.text.partition(MAIN)
                for tel in ("tel:911", "tel:555-0199", "tel:555-0100"):
                    self.assertIn(f"href='{tel}'", header, f"{name}: {tel}")
                self.assertIn("href='/report/emergency-help'", header,
                              f"{name}: the help link leaves the native pages")
                self.assertIn("555-0199 (demo)", header)
                self.assertIn("555-0100 (demo)", header)
                self.assertIn("DRAFT — not seated", header,
                              f"{name}: the help is not marked")
                self.assertIn("DRAFT — not seated", main,
                              f"{name}: the page's own sentences are not marked")

        # The receipt says only what the system knows: these words and no
        # others, so a named owner or a promised route cannot slip in.
        main = Page(pages["receipt"].text.partition(MAIN)[2])
        said = {chunk.strip() for chunk in main.text if chunk.strip()}
        self.assertEqual(said, {
            "Report receipt",
            "The report was initially admitted.",
            "A current admitted report is confirmed within the permitted "
            "receipt scope.",
            "This is a receipt, not confirmation of processing, delivery, or "
            "human response.",
            "Refresh this receipt", "DRAFT — not seated"})
        self.assertIn(f"/report/emergency-help?return={a['id']}",
                      a["page"].links, "the form's help link cannot return")
        # The 409 names the fields as the form does, never by their keys.
        conflict = Page(pages["409"].text)
        self.assertIn("What happened?", conflict.text)
        self.assertNotIn("content_text", " ".join(conflict.text))

    # ── abandoned attempts must not close reporting (maker 4855's finding) ─
    def _frozen_clock(self, instant):
        """web_attempts reads the time only through `datetime.now`; this
        pins it, so the window is crossed by moving the clock, never by
        sleeping."""
        from datetime import datetime
        from unittest import mock

        class Frozen(datetime):
            @classmethod
            def now(cls, tz=None):
                return instant if tz is None else instant.astimezone(tz)

        return mock.patch.object(self.attempts, "datetime", Frozen)

    def _crawl(self, limit):
        """Plain GET /report with no cookie kept, as a crawler does, until
        it is refused. Returns how many attempts were issued."""
        crawler = self.TestClient(self.api.app, base_url=ORIGIN)
        for issued in range(limit + 1):
            crawler.cookies.clear()
            if crawler.get("/report", follow_redirects=False).status_code != 303:
                return issued
        self.fail(f"the cap never refused after {limit + 1} attempts")

    def _issued_count(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FILTER (WHERE state = 'ISSUED'), "
                        "count(*) FILTER (WHERE state = 'COMMITTED') FROM "
                        "spine.member_web_attempts WHERE tenant_id = %s", (T1,))
            return cur.fetchone()

    def test_reporting_cannot_be_closed_by_abandoned_attempts(self):
        from datetime import datetime, timedelta, timezone
        cap = self.attempts.AUTHORITY._profile.live_issued_limit
        held, committed = self._issued_count()
        try:
            # MEASURED: abandoned attempts fill the cap and the next person
            # is refused.
            self.assertEqual(held + self._crawl(cap), cap,
                             "issuance did not close at the profile's cap")
            with self.assertLogs("packages.spine.api.member_front_door",
                                 "WARNING") as logged:
                closed = self.client.get("/report", follow_redirects=False)
            self.assertEqual(closed.status_code, 503)
            self.assertIn("Reporting or receipt access is unavailable.",
                          closed.text)
            # Door 4897's A4: the operator learns the cap closed, from the
            # campus id and the refusal's class, and nothing else.
            self.assertEqual(logged.output, [
                "WARNING:packages.spine.api.member_front_door:native "
                f"issuance refused: tenant={T1} refusal=Unavailable"])

            # A day later every one of those attempts is abandoned. The cap
            # does not count them even when cleanup removes nothing (a lagging
            # scheduler, or a principal RLS hides them from) ...
            from unittest import mock
            later = datetime.now(timezone.utc) + timedelta(days=1)
            with self._frozen_clock(later):
                with mock.patch.object(self.attempts.Authority, "cleanup",
                                       lambda authority, conn: None):
                    person = self.client.get("/report", follow_redirects=False)
                self.assertEqual(person.status_code, 303,
                                 "abandoned attempts closed reporting for good")
                # ... and none of them is deleted for being old: an attempt
                # leaves with its issued clock, never at the window, because
                # a slow composer's attempt looks exactly like an abandoned
                # one (door 4897's B2).
                self.assertEqual(self.client.get(
                    "/report", follow_redirects=False).status_code, 303)
            self.assertEqual(self._issued_count(), (cap + 2, committed),
                             "an attempt was deleted at the window, or a "
                             "committed one was touched")

            # The cap still refuses a real burst inside the window ...
            window = timedelta(
                seconds=self.attempts.AUTHORITY._profile.issued_seconds)
            with self._frozen_clock(later):
                self.assertEqual(self._crawl(cap), cap - 2)
            with self._frozen_clock(later + window - timedelta(seconds=1)):
                self.assertEqual(self.client.get(
                    "/report", follow_redirects=False).status_code, 503,
                    "the burst stopped counting before its window passed")
            # ... and a person arriving once it has passed gets the form.
            with self._frozen_clock(later + window + timedelta(seconds=1)):
                self.assertEqual(self.client.get(
                    "/report", follow_redirects=False).status_code, 303)
        finally:
            # Attempts stamped in the frozen future would fill the cap for
            # every later test in this class.
            with self.conn.cursor() as cur:
                cur.execute("DELETE FROM spine.member_web_attempts WHERE "
                            "tenant_id = %s AND state = 'ISSUED'", (T1,))

    def test_a_slow_composer_keeps_the_report_when_someone_else_issues(self):
        """Door 4897's B2. A person who takes longer than the issued window
        to write must still land the report, whatever anyone else on the
        campus does meanwhile. Before the cure, the next person's issuance
        deleted the slow composer's attempt and the submit answered 403
        with the words gone."""
        from datetime import datetime, timedelta, timezone
        reports, _ = self._counts()
        slow = self._issue()
        window = timedelta(
            seconds=self.attempts.AUTHORITY._profile.issued_seconds)
        later = datetime.now(timezone.utc) + window + timedelta(seconds=1)
        other = self.TestClient(self.api.app, base_url=ORIGIN)
        try:
            with self._frozen_clock(later):
                self.assertEqual(other.get(
                    "/report", follow_redirects=False).status_code, 303)
                sent = self._post(slow)
            self.assertEqual(
                (sent.status_code, sent.headers.get("location")),
                (303, slow["receipt"]),
                "another person's issuance cost a slow composer the report")
            self.assertEqual(self._counts()[0], reports + 1)
        finally:
            # The other attempt is stamped in the frozen future.
            with self.conn.cursor() as cur:
                cur.execute("DELETE FROM spine.member_web_attempts WHERE "
                            "tenant_id = %s AND state = 'ISSUED'", (T1,))

    def test_an_abandoned_attempt_leaves_with_its_issued_clock(self):
        """The storage bound once nothing deletes at the window: issuance
        runs the cleanup owner, which deletes every attempt whose clock has
        expired. The row here is inside the window and its metadata clock
        is the binding's running one, so only its expired ISSUED clock can
        remove it (door 4915's A5, door 4916's A2)."""
        import uuid
        attempt = str(uuid.uuid4())
        policy = self.api.FICTIONAL_MEMBER_WEB_POLICY
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.retention_clocks (tenant_id, subject_ref, "
                "data_class, policy_ref, expires_at) VALUES (%s, "
                "'fd1c-test-expired', 'member_web_attempt', %s, "
                "now() - interval '1 second') RETURNING clock_id",
                (T1, policy))
            clock = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.member_web_attempts (tenant_id, attempt_id, "
                "key_id, generation_id, issuance_nonce, issued_at_canonical, "
                "credential_verifier, issuance_signature, issued_policy_ref, "
                "issued_policy_version, metadata_policy_ref, "
                "metadata_policy_version, issued_clock_id, metadata_clock_id) "
                "VALUES (%s, %s, 'fictional-v2', %s, %s, %s, %s, %s, %s, '1', "
                "%s, '1', %s, %s)",
                (T1, attempt, str(uuid.uuid4()), "A" * 43,
                 self.attempts.utc(self.attempts.datetime.now(
                     self.attempts.timezone.utc)),
                 bytes(32), bytes(32), policy, policy, clock,
                 self.attempts.AUTHORITY._profile.metadata_clock_id))
        try:
            self._issue()
            with self.conn.cursor() as cur:
                cur.execute("SELECT count(*) FROM spine.member_web_attempts "
                            "WHERE tenant_id = %s AND attempt_id = %s",
                            (T1, attempt))
                self.assertEqual(cur.fetchone()[0], 0,
                                 "an attempt outlived its expired issued clock")
        finally:
            # A red here must not spread: the cap test counts every ISSUED
            # row (door 4916's A1).
            with self.conn.cursor() as cur:
                cur.execute("DELETE FROM spine.member_web_attempts WHERE "
                            "tenant_id = %s AND attempt_id = %s",
                            (T1, attempt))
                cur.execute("DELETE FROM spine.retention_clocks WHERE "
                            "tenant_id = %s AND clock_id = %s", (T1, clock))

    # ── a dead attempt keeps the person's words (door 4897's B2, option 2) ─
    def _kill(self, a):
        """The attempt's row is gone, as its clock's cleanup leaves it."""
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM spine.member_web_attempts WHERE "
                        "tenant_id = %s AND attempt_id = %s", (T1, a["id"]))

    def _admitting(self):
        """The resend must be ADMITTED (a report row), not queued by the
        damper's per-minute window this module's other sends share."""
        from unittest import mock

        from packages.spine.intake import damper
        return mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 1000})

    def _rescued(self, response, words, dead):
        """A dead attempt's POST answered with a fresh form: the sentence
        above it, the words refilled, a NEW attempt with its own cookie.
        Returns that attempt, shaped as `_issue` returns one."""
        self.assertEqual(response.status_code, 200, response.text[:300])
        main = response.text.partition(MAIN)[2]
        self.assertIn(f"<p>{RESCUE}</p>", main)
        self.assertLess(main.index(RESCUE), main.index("<form"),
                        "the sentence is not above the form")
        page = Page(response.text)
        self.assertEqual(len(page.forms), 1, "no single form came back")
        action = page.forms[0]["action"]
        prefix, suffix = "/report/attempts/", "/submissions"
        self.assertTrue(action.startswith(prefix) and action.endswith(suffix),
                        action)
        fresh = action[len(prefix):-len(suffix)]
        self.assertNotEqual(fresh, dead["id"], "the form posts to the dead attempt")
        self.assertEqual(page.controls["content_text"], words)
        self.assertEqual(page.controls["reporter_ref"], CONTACT)
        cookie = response.headers.get("set-cookie", "").lower()
        for part in ("secure", "httponly", "samesite=lax",
                     f"path=/report/attempts/{fresh}/"):
            self.assertIn(part, cookie)
        return {"id": fresh, "csrf": page.controls["csrf_token"],
                "action": action, "receipt": f"/report/attempts/{fresh}/receipt"}

    def test_a_dead_attempt_keeps_the_words_in_a_fresh_form(self):
        """Door 4897's B2, option 2. An attempt that can no longer be
        honoured (its row gone, its cookie lost) must not cost the person
        the words in their own request: they come back in a fresh form,
        unsent, and nothing is stored until that form is sent."""
        reports, cards = self._counts()
        dead = self._issue()
        self._kill(dead)
        words = f"{STORY} (dead {dead['id'][:8]})"
        fresh = self._rescued(self._post(dead, story=words), words, dead)
        self.assertEqual(self._counts(), (reports, cards),
                         "a dead attempt stored a report")
        self.assertIsNone(self._row(dead["id"]), "the dead attempt came back")
        # A browser that lost the cookie (restarted, or cleared) holds a
        # form for a live attempt it can no longer send: the same answer.
        live, bare = self._issue(), self.TestClient(self.api.app, base_url=ORIGIN)
        lost = f"{STORY} (cookie lost {live['id'][:8]})"
        self._rescued(self._post(live, story=lost, client=bare), lost, live)
        # Another attempt's cookie on a COMMITTED attempt answers exactly
        # as a missing attempt does, so the answer tells a stranger nothing.
        done = self._issue()
        with self._admitting():
            self.assertEqual(self._post(done).status_code, 303)
        stranger = self.TestClient(self.api.app, base_url=ORIGIN)
        crossed = stranger.post(
            done["action"], headers={"origin": ORIGIN,
                                     "cookie": f"{COOKIE}={live['secret']}"},
            data={"csrf_token": done["csrf"], "content_text": words,
                  "reporter_ref": CONTACT, "occurred_at": ""},
            follow_redirects=False)
        self._rescued(crossed, words, done)
        self.assertEqual(self._counts(), (reports + 1, cards + 1))
        # The fresh form sends: one report, under the fresh attempt.
        with self._admitting():
            resend = self._post(fresh, story=words)
        self.assertEqual((resend.status_code, resend.headers.get("location")),
                         (303, fresh["receipt"]), resend.text[:300])
        self.assertEqual(self._counts(), (reports + 2, cards + 2))
        self.assertEqual(self._row(fresh["id"])[0], "COMMITTED")

    def test_a_restart_keeps_the_words_in_a_fresh_form(self):
        """Door 4897's B2 note: a restart gives every attempt a dead
        generation, so a composer's submit lost the words the same way.
        An attempt the cookie proves COMMITTED is not offered again: it
        was sent, and its answer stays the honest 503."""
        reports, cards = self._counts()
        composing, sent = self._issue(), self._issue()
        with self._admitting():
            self.assertEqual(self._post(sent).status_code, 303)
        self._serve(T1)  # a restart: new generation and key, old ones gone
        words = f"{STORY} (restart {composing['id'][:8]})"
        fresh = self._rescued(self._post(composing, story=words), words,
                              composing)
        self.assertEqual(self._counts(), (reports + 1, cards + 1))
        with self._admitting():
            resend = self._post(fresh, story=words)
        self.assertEqual((resend.status_code, resend.headers.get("location")),
                         (303, fresh["receipt"]), resend.text[:300])
        self.assertEqual(self._counts(), (reports + 2, cards + 2))
        again = self._post(sent)
        self.assertEqual(again.status_code, 503, again.text[:300])
        self.assertEqual(Page(again.text).forms, [],
                         "a committed attempt was offered as unsent")
        self.assertNotIn(RESCUE, again.text)
        self.assertNotIn(RESCUE_CLOSED, again.text)
        self.assertEqual(Page(again.text).readonly, [],
                         "a committed attempt's words were called unsent")
        self.assertEqual(self._counts(), (reports + 2, cards + 2))

    def test_a_dead_attempt_with_issuance_closed_echoes_the_words(self):
        """With issuance closed at the cap, no fresh form can be issued:
        the 503 page shows the words read-only, escaped, under its own lead
        and the standing guidance, so even then nothing is lost. The refused
        issuance is logged as GET /report logs it, without the words (door
        4942's A4)."""
        import dataclasses
        from unittest import mock
        reports, cards = self._counts()
        dead = self._issue()
        self._kill(dead)
        self._issue()  # one live attempt in the window fills a cap of 1
        closed = dataclasses.replace(self.attempts.AUTHORITY._profile,
                                     live_issued_limit=1)
        with mock.patch.object(self.attempts.AUTHORITY, "_profile", closed):
            with self.assertLogs("packages.spine.api.member_front_door",
                                 "WARNING") as logged:
                refused = self._post(dead, story=ADVERSE)
        self.assertEqual(logged.output, [
            "WARNING:packages.spine.api.member_front_door:native "
            f"issuance refused: tenant={T1} refusal=Unavailable"])
        self.assertFalse(any("alert" in line or CONTACT in line
                             for line in logged.output), "the log carries words")
        self.assertEqual(refused.status_code, 503, refused.text[:300])
        self.assertNotIn("set-cookie", refused.headers)
        page = Page(refused.text)
        self.assertEqual(page.forms, [], "a closed issuance gave a form")
        self.assertEqual(page.readonly, [ADVERSE, CONTACT, ""],
                         "the words are not shown read-only")
        self.assertNotIn("<script>alert(", refused.text)
        main = refused.text.partition(MAIN)[2]
        self.assertIn(f"<p>{RESCUE_CLOSED}</p>", main)
        self.assertNotIn(RESCUE, main)
        self.assertLess(main.index(RESCUE_CLOSED), main.index("<textarea readonly"))
        self.assertIn("Reporting or receipt access is unavailable.", main)
        self.assertEqual(self._counts(), (reports, cards))

    def test_the_rescued_words_are_escaped_and_nothing_is_stored(self):
        """Family 6's injection string, given back by the fresh form: as
        text, never markup, and the submission function never runs."""
        reports, cards = self._counts()
        dead = self._issue()
        self._kill(dead)
        from unittest import mock
        with mock.patch.object(self.api, "submit_report",
                               wraps=self.api.submit_report) as producer:
            back = self._post(dead, story=ADVERSE, contact=ADVERSE)
        self.assertEqual(producer.call_count, 0, "a dead attempt reached intake")
        self.assertEqual(back.status_code, 200, back.text[:300])
        page = Page(back.text)
        self.assertEqual((page.controls["content_text"],
                          page.controls["reporter_ref"]), (ADVERSE, ADVERSE))
        self.assertNotIn("<script>alert(", back.text)
        self.assertIn("&lt;script&gt;", back.text)
        self.assertEqual(self._counts(), (reports, cards))

    def test_a_closed_attempt_its_cookie_proves_is_not_offered_again(self):
        """Doors 4941 and 4942, A1: CLOSED is set only from COMMITTED
        (`web_attempts.close_source_mapping`), so a CLOSED attempt was sent.
        Its own cookie's re-POST answers the standing 503: no fresh form,
        and its words are not called unsent."""
        reports, cards = self._counts()
        a = self._issue()
        with self._admitting():
            self.assertEqual(self._post(a).status_code, 303)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.member_web_attempts SET state = 'CLOSED' "
                        "WHERE tenant_id = %s AND attempt_id = %s", (T1, a["id"]))
        again = self._post(a)
        self.assertEqual(again.status_code, 503, again.text[:300])
        page = Page(again.text)
        self.assertEqual(page.forms, [], "a sent attempt was offered as unsent")
        self.assertEqual(page.readonly, [], "a sent attempt's words were called unsent")
        self.assertNotIn(RESCUE, again.text)
        self.assertNotIn(RESCUE_CLOSED, again.text)
        self.assertNotIn("set-cookie", again.headers)
        self.assertEqual(self._counts(), (reports + 1, cards + 1))

    def test_a_stopped_authority_or_a_database_fault_keeps_the_words(self):
        """Door 4941's A4: the two paths that still reached the bare 503.
        A same-Origin page request now shows its words read-only under the
        503 lead; a request with no Origin keeps the bare page; nothing is
        stored."""
        import contextlib
        from unittest import mock

        @contextlib.contextmanager
        def stopped():
            self.attempts.AUTHORITY.stop_and_wait()
            try:
                yield
            finally:
                self._serve(T1)

        faults = {
            "authority stopped": stopped,
            "database fault": lambda: mock.patch.object(
                self.attempts, "_tenant",
                side_effect=psycopg.OperationalError("fictional database fault")),
        }
        reports = self._counts()
        for name, fault in faults.items():
            with self.subTest(path=name):
                a = self._issue()
                words = f"{STORY} ({name} {a['id'][:8]})"
                body = {"csrf_token": a["csrf"], "content_text": words,
                        "reporter_ref": CONTACT, "occurred_at": ""}
                with fault():
                    held = self._post(a, story=words)
                    bare = self.client.post(a["action"], data=body,
                                            follow_redirects=False)
                self.assertEqual(held.status_code, 503, held.text[:300])
                self.assertNotIn("set-cookie", held.headers)
                page = Page(held.text)
                self.assertEqual(page.forms, [])
                self.assertEqual(page.readonly, [words, CONTACT, ""],
                                 "the words are not shown read-only")
                main = held.text.partition(MAIN)[2]
                self.assertIn(f"<p>{RESCUE_CLOSED}</p>", main)
                self.assertLess(main.index(RESCUE_CLOSED),
                                main.index("<textarea readonly"))
                self.assertIn("Reporting or receipt access is unavailable.", main)
                self.assertEqual(bare.status_code, 503, bare.text[:300])
                self.assertEqual(Page(bare.text).readonly, [],
                                 "a request with no Origin was given its words")
                self.assertEqual(self._row(a["id"])[0], "ISSUED")
        self.assertEqual(self._counts(), reports)

    def test_a_received_report_is_not_called_unsent_when_the_page_cannot_read_it(self):
        """Door 4941 r2 A1. With the authority stopped the row cannot be
        read, so the 503 page cannot know that an own-cookie resend of a
        COMMITTED attempt already landed: its lead says a receipt means it
        was received, above the read-only words."""
        reports, cards = self._counts()
        a = self._issue()
        with self._admitting():
            self.assertEqual(self._post(a).status_code, 303)
        self.attempts.AUTHORITY.stop_and_wait()
        try:
            again = self._post(a)
        finally:
            self._serve(T1)
        self.assertEqual(again.status_code, 503, again.text[:300])
        main = again.text.partition(MAIN)[2]
        self.assertIn(RECEIVED, main, "a received report was called unsent")
        self.assertIn(f"<p>{RESCUE_CLOSED}</p>", main)
        self.assertLess(main.index(RECEIVED), main.index("<textarea readonly"))
        self.assertEqual(Page(again.text).readonly,
                         [f"{STORY} (attempt {a['id'][:8]})", CONTACT, ""])
        self.assertEqual(self._counts(), (reports + 1, cards + 1))

    def test_a_commit_time_error_is_never_answered_unsent(self):
        """Door 4942 r2 A1. An error answered to the COMMIT itself, with a
        sqlstate outside 08 (57P01, an operator's shutdown), leaves the
        outcome unknown to the server: the report may have landed. The
        person is never told those words are unsent. A report that landed
        shows its receipt (to a JSON client, the ordinary send's status);
        one the fresh read proves unsent answers the standing 503, with the
        words read-only for a page request, and its attempt stays open to
        send again."""
        from unittest import mock
        real_exit = psycopg.Transaction.__exit__

        def failing_commit(landed):
            once = [True]  # the submission's COMMIT only, not the fresh read after it

            def exit_(tx, exc_type, exc, tb):
                # The main transaction's name is empty (psycopg 3.3), never None.
                if exc_type is None and not tx.savepoint_name and once and once.pop():
                    fault = psycopg.errors.AdminShutdown("fictional shutdown at commit")
                    if landed:
                        real_exit(tx, None, None, None)
                    else:
                        real_exit(tx, type(fault), fault, None)
                    raise fault
                return real_exit(tx, exc_type, exc, tb)
            return mock.patch.object(psycopg.Transaction, "__exit__", exit_)

        for landed, kind in ((True, "html"), (False, "html"),
                             (True, "json"), (False, "json")):
            with self.subTest(landed=landed, kind=kind):
                reports, cards = self._counts()
                a = self._issue()
                words = f"{STORY} (commit {landed} {kind} {a['id'][:8]})"
                with self._admitting(), failing_commit(landed):
                    told = self.client.post(
                        a["action"], data={"csrf_token": a["csrf"],
                                           "content_text": words,
                                           "reporter_ref": CONTACT,
                                           "occurred_at": ""},
                        headers={"origin": ORIGIN, "accept": "application/json"
                                 if kind == "json" else "text/html"},
                        follow_redirects=False)
                if landed:
                    self.assertEqual(Page(told.text).readonly, [],
                                     "words that may have landed were called unsent")
                    self.assertNotIn("unsent", told.text)
                    self.assertEqual(self._row(a["id"])[0], "COMMITTED")
                    self.assertEqual(self._counts(), (reports + 1, cards + 1))
                else:
                    self.assertEqual(told.status_code, 503, told.text[:300])
                    self.assertIn("This does not establish whether an earlier "
                                  "submission was received.", told.text)
                    self.assertEqual(self._row(a["id"])[0], "ISSUED")
                    self.assertEqual(self._counts(), (reports, cards))
                if (landed, kind) == (True, "html"):
                    self.assertEqual(told.status_code, 200, told.text[:300])
                    self.assertIn("The report was initially admitted.", told.text)
                elif (landed, kind) == (True, "json"):
                    # Door 4942 r3 A1: the ordinary send's status, 201 admitted.
                    self.assertEqual(told.status_code, 201, told.text[:300])
                    self.assertEqual(told.json()["initial_outcome"]
                                     ["initial_disposition"], "admitted")
                elif kind == "html":
                    # Door 4941 r3 A1: the fresh read, under the row lock and
                    # the person's own cookie, proves nothing was sent.
                    self.assertEqual(Page(told.text).readonly, [words, CONTACT, ""],
                                     "words proven unsent were dropped")
                    self.assertIn(f"<p>{RESCUE_CLOSED}</p>", told.text)
                else:
                    self.assertEqual(Page(told.text).readonly, [],
                                     "a JSON request was given its words")

    def test_every_refusal_still_answers_on_a_dead_attempt(self):
        """Only a well-formed, same-origin page request is given its words
        back. Every refusal that answered before still answers, unchanged,
        and echoes nothing; a live attempt still refuses a forged token."""
        dead, live = self._issue(), self._issue()
        self._kill(dead)
        marker = f"fictional-marker-{dead['id'][:8]}"
        body = {"csrf_token": dead["csrf"], "content_text": marker,
                "reporter_ref": CONTACT, "occurred_at": ""}
        same = {"origin": ORIGIN}
        cases = {
            "wrong Origin": (403, dict(data=body, headers={
                "origin": "https://elsewhere.example.edu"})),
            "no Origin": (403, dict(data=body)),
            "two Origin headers": (403, dict(data=body, headers=[
                ("origin", ORIGIN), ("origin", "https://elsewhere.example.edu")])),
            "JSON": (403, dict(data=body, headers={
                **same, "accept": "application/json"})),
            "no anti-forgery token": (403, dict(data={
                k: v for k, v in body.items() if k != "csrf_token"},
                headers=same)),
            "oversize": (413, dict(data={**body, "content_text": "x" * 262145},
                                   headers=same)),
            "unknown field": (400, dict(data={**body, "extra": "x"},
                                        headers=same)),
            "text/plain": (415, dict(content=f"content_text={marker}",
                                     headers={**same,
                                              "content-type": "text/plain"})),
        }
        reports = self._counts()
        for name, (status, kwargs) in cases.items():
            with self.subTest(refusal=name):
                answer = self.client.post(dead["action"],
                                          follow_redirects=False, **kwargs)
                self.assertEqual(answer.status_code, status, answer.text[:300])
                self.assertNotIn("set-cookie", answer.headers)
                self.assertNotIn("<form", answer.text)
                self.assertNotIn(marker, answer.text)
        forged = self._post({**live, "csrf": dead["csrf"]}, story=marker)
        self.assertEqual(forged.status_code, 403, forged.text[:300])
        self.assertNotIn("<form", forged.text)
        self.assertEqual(self._row(live["id"])[0], "ISSUED")
        self.assertEqual(self._counts(), reports)

    # ── legacy intake must not depend on the web authority ───────────────
    def _queue_web_reports(self, n):
        """n native submissions the damper QUEUES (its cap patched to zero
        for the duration), each a committed attempt with disposition
        `queued` and a claimable overflow row."""
        from unittest import mock

        from packages.spine.intake import damper
        attempts = [self._issue() for _ in range(n)]
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            for a in attempts:
                self.assertEqual(self._post(a).status_code, 303)
        for a in attempts:
            self.assertEqual(self._row(a["id"])[:2], ("COMMITTED", "queued"))
        return attempts

    def _drain(self, limit):
        """The standing worker's path: damper.drain_overflow on its own
        connection with the campus context set."""
        from packages.spine.intake import damper
        with psycopg.connect(db_util.DSN, autocommit=True) as drainer:
            drainer.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T1,))
            return damper.drain_overflow(drainer, tenant_id=T1,
                                         source_channel="member_web",
                                         limit=limit)

    def _overflow_id(self, a):
        with self.conn.cursor() as cur:
            cur.execute("SELECT origin_overflow_id::text FROM "
                        "spine.member_web_attempts WHERE tenant_id = %s AND "
                        "attempt_id = %s", (T1, a["id"]))
            return cur.fetchone()[0]

    def _linked(self, a):
        with self.conn.cursor() as cur:
            cur.execute("SELECT current_report_id, (SELECT count(*) FROM "
                        "spine.intake_overflow o WHERE o.tenant_id = "
                        "a.tenant_id AND o.overflow_id = a.origin_overflow_id) "
                        "FROM spine.member_web_attempts a WHERE tenant_id = %s "
                        "AND attempt_id = %s", (T1, a["id"]))
            return cur.fetchone()

    def test_web_authority_stopped_legacy_reports_still_land(self):
        with self._admitting():
            reports, _ = self._counts()
            self.attempts.AUTHORITY.stop_and_wait()
            try:
                web = self.client.post("/api/reports", json={
                    "content_text": "Fictional: the Loop Hall lift is stuck "
                                    "between the second and third floors.",
                    "reporter_ref": CONTACT})
                self.assertEqual((web.status_code, web.json()["disposition"]),
                                 (200, "admitted"))
                sms = self.client.post("/webhooks/sms/inbound", json={
                    "from_number": "+15550142",
                    "body": "Fictional: the Loop Annex doors will not open."})
                self.assertEqual((sms.status_code, sms.json()["disposition"]),
                                 (200, "admitted"))
                self.assertEqual(self._counts()[0], reports + 2)
            finally:
                self._serve(T1)

    def test_web_authority_stopped_a_queued_web_report_still_lands(self):
        linked, unlinked = self._queue_web_reports(2)
        # Serving: the drain lands the first queued report and links it.
        self.assertEqual([d["overflow_id"] for d in self._drain(1)],
                         [self._overflow_id(linked)])
        report_id, queued = self._linked(linked)
        self.assertIsNotNone(report_id, "a serving drain did not link")
        self.assertEqual(queued, 0)
        receipt = self.client.get(linked["receipt"], follow_redirects=False)
        self.assertIn("The report was initially queued.", receipt.text)
        self.assertIn("A current admitted report is confirmed", receipt.text)
        # Stopped: the second still lands; its attempt is linked to nothing.
        overflow = self._overflow_id(unlinked)
        self.attempts.AUTHORITY.stop_and_wait()
        try:
            self.assertIn(overflow, [d["overflow_id"] for d in self._drain(5)],
                          "a stopped web authority held the queue")
            self.assertEqual(self._linked(unlinked), (None, 0))
        finally:
            self._serve(T1)

    def test_web_authority_restarted_an_earlier_queued_web_report_still_lands(self):
        [earlier] = self._queue_web_reports(1)
        overflow = self._overflow_id(earlier)
        self._serve(T1)  # a restart: new generation and key, old ones gone
        self.assertIn(overflow, [d["overflow_id"] for d in self._drain(5)],
                      "an earlier generation's queued report blocked the drain")
        self.assertEqual(self._linked(earlier), (None, 0))

    def test_a_contradicted_queue_row_does_not_refuse_the_arriving_report(self):
        """Door 4897's A2, against main's R2-2 law (damper.py): a poisoned
        queue row must never take down the ARRIVING member's report. One
        queued web report's attempt is tampered (its `current_report_id`
        names another report, which no lawful path writes). The standing
        worker still refuses it loudly; a person's native submission lands
        anyway, and the contradicted row leaves the queue for quarantine
        with its words, never landed under the wrong lineage."""
        from unittest import mock

        from packages.spine.intake import damper
        landed = self._issue()
        self.assertEqual(self._post(landed).status_code, 303)
        other_report = self._row(landed["id"])[2]
        self._drain(100)  # the contradicted row must be the queue's head
        [queued] = self._queue_web_reports(1)
        overflow = self._overflow_id(queued)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.member_web_attempts SET "
                        "current_report_id = %s WHERE tenant_id = %s AND "
                        "attempt_id = %s", (other_report, T1, queued["id"]))
        with self.assertRaisesRegex(RuntimeError, "FD1C_LINEAGE_CONFLICT"):
            self._drain(5)
        reports, _ = self._counts()
        arriving = self._issue()
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 1000}):
            with self.assertLogs("packages.spine.intake.damper",
                                 "ERROR") as logged:
                sent = self._post(arriving)
                self.assertEqual(
                    (sent.status_code, sent.headers.get("location")),
                    (303, arriving["receipt"]),
                    "a contradicted queue row refused the arriving report")
        self.assertEqual(self._counts()[0], reports + 1,
                         "the contradicted row landed, or the arriving one did not")
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.staging_quarantine WHERE "
                        "tenant_id = %s AND staging_row->>'overflow_id' = %s",
                        (T1, overflow))
            self.assertEqual(cur.fetchone()[0], 1)
        self.assertEqual(self._linked(queued), (other_report, 0))
        # Door 4915's A2: the line is written inside the arriving
        # submission's transaction, so it says the quarantine commits with
        # it, not that it already happened. Ids and the class only.
        self.assertEqual(logged.output, [
            "ERROR:packages.spine.intake.damper:quarantining a queued "
            "report on a receipt-lineage row fault (commits with the "
            f"arriving submission): tenant={T1} channel=member_web "
            f"overflow={overflow} refusal=RuntimeError"])

    def test_an_owner_failure_leaves_the_queued_report_queued(self):
        """Door 4915's A1. Inside a submission, only a fault of the row
        itself sends a queued report to quarantine. When the source owner
        cannot associate the drained report (here it answers nothing, and
        only on the drain's call), the row stays queued under its receipt,
        that drain stops, the arriving report still lands, and the standing
        worker still raises."""
        from unittest import mock

        from packages.spine.intake import damper
        self._drain(100)  # this report must be the queue's head
        [queued] = self._queue_web_reports(1)
        overflow = self._overflow_id(queued)
        owner = self.attempts.AUTHORITY._source_owner

        def no_association_on_the_drain(cur, tenant, report, overflow_id):
            if report and overflow_id:
                return None
            return owner(cur, tenant, report, overflow_id)

        reports, _ = self._counts()
        arriving = self._issue()
        with mock.patch.object(self.attempts.AUTHORITY, "_source_owner",
                               no_association_on_the_drain):
            with self.assertRaisesRegex(RuntimeError, "FD1C_LINEAGE_POLICY"):
                self._drain(5)
            with mock.patch.dict(damper.ADMISSION,
                                 {"unverified_per_window": 1000}):
                with self.assertLogs("packages.spine.intake.damper",
                                     "ERROR") as logged:
                    sent = self._post(arriving)
                    self.assertEqual(
                        (sent.status_code, sent.headers.get("location")),
                        (303, arriving["receipt"]),
                        "an owner failure refused the arriving report")
        self.assertEqual(self._counts()[0], reports + 1)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.staging_quarantine WHERE "
                        "tenant_id = %s AND staging_row->>'overflow_id' = %s",
                        (T1, overflow))
            self.assertEqual(cur.fetchone()[0], 0, "a report the owner "
                             "could not associate was quarantined")
        self.assertEqual(self._linked(queued), (None, 1))
        self.assertEqual(logged.output, [
            "ERROR:packages.spine.intake.damper:leaving a queued report "
            "queued on a receipt-lineage owner failure and stopping this "
            "drain (the arriving submission continues): "
            f"tenant={T1} channel=member_web overflow={overflow} "
            "refusal=RuntimeError"])
        # Once the owner answers again, the worker lands and links it.
        self.assertIn(overflow, [d["overflow_id"] for d in self._drain(5)])
        self.assertIsNotNone(self._linked(queued)[0])
