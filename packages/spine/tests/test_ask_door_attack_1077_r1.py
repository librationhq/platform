"""THE ATTACK ON ISSUE 1077, ROUND ONE: what a real campus reads under the
ask door's deeper paths when the member web build is served.

The change bounds what the framework answers before a handler runs: "a
deeper or doubled-slash path (`/ask/a/b`, `/ask//short`, `//ask/short`: 404
JSON, or the web shell where one is built)" carries no draft-register text
and no `NOT_SEATED` on a campus that is not fictional (its claim 7). Its own
witness runs where no build exists (CI: `web/dist` is git-ignored), so it
meets only the 404 JSON.

Where the build is served (`app.mount_console`, the process's one runtime),
the SPA fallback answers those paths with the member web shell, whose
first bytes carry an unseated paragraph beside "DRAFT — not seated"
(`web/index.html`). Under `/ask/` the door's own policy (`DoorPolicy`) puts
`default-src 'none'` on that answer, so no script of the shell can run and
that static paragraph is exactly what she reads. Ruling 201: on a real
campus an unseated sentence cannot render.

The fixture is the repository's own shell source (a build rewrites only its
script and style tags). The app's routes are restored verbatim after, as
`test_health_seam` does, because modules share a shard process.

Every campus, word and number here is fictional.
"""
import html
import os
import pathlib
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
T1 = db_util.TENANT
#: Paths under the door that no door route matches: the change's own two
#: examples under `/ask/`, and her link with a segment appended.
DEEPER = ("/ask/a/b", "/ask//short", "/ask/" + "A" * 43 + "/x")


class TheShellUnderTheDoor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret-1077-r1"
        from fastapi.testclient import TestClient

        from packages.spine.api import app as app_mod
        cls.app = app_mod.app
        cls.dist = pathlib.Path(tempfile.mkdtemp(prefix="ask-1077-r1-dist-"))
        (cls.dist / "assets").mkdir()
        shutil.copyfile(REPO / "web" / "index.html", cls.dist / "index.html")
        cls._saved_routes = list(cls.app.router.routes)
        cls.app.router.routes[:] = [
            r for r in cls._saved_routes
            if getattr(r, "path", None) != "/{spa_path:path}"
            and getattr(r, "name", None) != "console-assets"]
        app_mod.mount_console(cls.app, cls.dist)
        cls.client = TestClient(cls.app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        # the precondition, outside the marked test so it can never pass
        # as the expected failure: the build is served (a client-routed
        # path outside the door answers the shell)
        r = cls.client.get("/console")
        if not (r.status_code == 200 and 'id="root"' in r.text):
            raise AssertionError("the member web build is not served")

    @classmethod
    def tearDownClass(cls):
        cls.app.router.routes[:] = cls._saved_routes
        cls.client.close()
        cls.conn.close()
        shutil.rmtree(cls.dist, ignore_errors=True)
        db_util.stop_db()

    @unittest.expectedFailure
    def test_a_deeper_path_on_a_real_campus_shows_no_unseated_sentence(self):
        """OPEN: there before this change, which neither touches nor makes
        it reachable; and under a condition the member web page says is not
        supported yet (`web/src/ReportPage.tsx` 490-492: "until it lands
        this page is fictional only"). The change's claim 7 says otherwise.
        EXPECTED_FAILURE: no answer under the ask door's paths shows the member web shell's unseated paragraph and its sentence mark on a campus that is not fictional (WS-1's instrument refuses the member web page on a real campus, or the door answers its deeper paths itself)
        EXPECTED_FAILURE_PATH: packages/spine/api/app.py
        EXPECTED_FAILURE_PATH: packages/spine/api/ask_door.py
        EXPECTED_FAILURE_PATH: web/index.html
        """
        from packages.spine.api import receipt_door
        self.conn.execute("UPDATE spine.tenants SET synthetic = false "
                          "WHERE tenant_id = %s", (T1,))
        try:
            shown = {}
            for path in DEEPER:
                self.client.cookies.clear()
                r = self.client.get(path)
                page = html.unescape(r.content.decode("utf-8", "replace"))
                if receipt_door.NOT_SEATED in page:
                    # what she reads: the door's policy runs no script
                    shown[path] = (r.status_code, r.headers.get(
                        "content-security-policy", "").split(";")[0])
        finally:
            self.conn.execute("UPDATE spine.tenants SET synthetic = true "
                              "WHERE tenant_id = %s", (T1,))
        self.assertEqual(shown, {}, "the sentence mark on a real campus")


if __name__ == "__main__":
    unittest.main()
