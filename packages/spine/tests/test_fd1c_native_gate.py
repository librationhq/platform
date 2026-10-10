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
bounds) are not witnessed by this module. A "dropped response" below is a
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


class Page(html.parser.HTMLParser):
    """The served markup, read as markup: forms, controls and their values,
    labels, links and every script element."""

    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.forms, self.controls, self.labels = [], {}, {}
        self.links, self.scripts, self.text = [], 0, []
        self._textarea = self._label = None
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "form":
            self.forms.append(a)
        if tag in ("input", "textarea") and a.get("name"):
            self.controls[a["name"]] = a.get("value", "")
            if tag == "textarea":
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
        if self._textarea is not None:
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
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_MEMBER_WEB_ORIGIN"] = ORIGIN
        from fastapi.testclient import TestClient

        from packages.spine.api import app as api
        from packages.spine.intake import web_attempts as attempts
        cls.TestClient, cls.api, cls.attempts = TestClient, api, attempts
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, 'northfield', "
                "'Northfield College (fictional, not synthetic)', false)",
                (T_REAL,))
        cls.client = TestClient(api.app, base_url=ORIGIN)
        cls._serve(T1)

    @classmethod
    def tearDownClass(cls):
        cls._forget()
        os.environ.pop("SPINE_MEMBER_WEB_ORIGIN", None)
        cls.conn.close()
        db_util.stop_db()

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
        return {"id": attempt, "set_cookie": entry.headers["set-cookie"],
                "secret": client.cookies.get(
                    COOKIE, path=f"/report/attempts/{attempt}/"),
                "form": form, "page": page, "csrf": page.controls["csrf_token"],
                "action": f"/report/attempts/{attempt}/submissions",
                "receipt": f"/report/attempts/{attempt}/receipt"}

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
