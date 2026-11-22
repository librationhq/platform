"""Accessibility inputs from the served member routes, with fictional storage."""
import hashlib
import html
import json
import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from tempfile import TemporaryDirectory
from unittest.mock import MagicMock, patch
from urllib.parse import parse_qs, urlsplit

import psycopg
from fastapi import FastAPI
from fastapi.routing import iter_route_contexts
from fastapi.testclient import TestClient

from packages.spine import ride_back
from packages.spine.api import app as api
from packages.spine.api import receipt_door, session

WEB = pathlib.Path(__file__).resolve().parents[3] / "web"
FIXTURE_ID = "20000000-0000-4000-8000-000000000054"
RECEIPT = "fictional-accessibility-receipt"
STOP = "fictional-accessibility-email-link"
PLACE = "Fictional north ramp"
REPLY = "The fictional ramp light is still out."
APPEAL = "fictional-accessibility-appeal-receipt"
ISSUER = "https://campus-login.example.edu"


# Named responses from the 31-state fixture qualified on the original member audit.
KNOWN_MEMBER_PAGES = {
    "receipt status", "receipt contest empty", "receipt contest accepted", "receipt with two contests",
    "receipt unrouted", "receipt routed", "receipt done", "receipt closed_verified",
    "receipt closed_unverified", "receipt not_campus", "receipt reopened", "receipt unknown",
    "receipt returned", "receipt missing place", "receipt refused", "receipt unavailable",
    "unanchored appeal receipt", "receipt emergency contest admitted", "receipt emergency contest queued",
    "report API appeal refusal", "notice active", "notice expired", "notice state notice_resolved",
    "notice state expired", "notice state withdrawn", "notice state rejected", "notice state unknown",
    "notice reply form", "notice reply recorded", "email opt-out confirmation", "email opt-out recorded",
}


def is_html(media_type: str | None) -> bool:
    return bool(media_type and media_type.split(";", 1)[0].strip().lower() == "text/html")


class BrowserLaunchDiagnostics(unittest.TestCase):
    def required_browser(self, body, *, member_report=False):
        node = shutil.which("node")
        self.assertIsNotNone(node, "Node is required to run the accessibility audit")
        with tempfile.TemporaryDirectory(prefix="libration-browser-fixture-") as directory:
            executable = pathlib.Path(directory) / "fictional-chromium"
            executable.write_text(
                "#!/usr/bin/env node\n"
                'if (process.argv.includes("--version")) {\n'
                '  console.log("Google Chrome for Testing 159.0.0.0");\n'
                '  process.exit(0);\n'
                '}\n' + body,
                encoding="utf-8",
            )
            executable.chmod(0o700)
            result = subprocess.run(
                [node, "src/a11y.chromium.mjs", "--server", *(["--member-report"] if member_report else [])],
                cwd=WEB, input=json.dumps({"fixture": "<!doctype html><title>Fictional page</title>"}),
                env={
                    "PATH": os.environ.get("PATH", ""),
                    "LIBRATION_BROWSER_SHELL": str(executable),
                    "LIBRATION_REQUIRE_BROWSER": "1",
                },
                encoding="utf-8", capture_output=True, timeout=15,
            )
        self.assertEqual(result.returncode, 1, result.stderr)
        if member_report:
            self.assertEqual(result.stderr, "")
            return json.loads(result.stdout)
        self.assertEqual(result.stdout, "")
        return result.stderr

    def test_chromium_profile_cleanup(self):
        node = shutil.which("node")
        self.assertIsNotNone(node, "Node is required to check Chromium profile cleanup")
        result = subprocess.run(
            [node, "--test", "src/a11y.profile.test.mjs"], cwd=WEB,
            capture_output=True, text=True, timeout=20,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_required_chromium_classifies_startup_failure_without_raw_stderr(self):
        cases = (
            ("No usable sandbox!", "sandbox unavailable"),
            ("Remote debugging pipe file descriptors are not open.", "DevTools pipe unavailable"),
            ("error while loading shared libraries: fictional.so", "browser library unavailable"),
            ("unexpected startup detail", "unclassified startup failure"),
        )
        for diagnostic, category in cases:
            with self.subTest(category=category):
                message = json.dumps(diagnostic + "\nFictional fixture path /not-for-output\n")
                observed = self.required_browser(
                    f"process.stderr.write({message}, () => process.exit(23));"
                )
                self.assertIn(
                    f"Chromium startup failed at Target.createTarget (exit 23): {category}.", observed
                )
                self.assertNotIn("/not-for-output", observed)

    def test_required_chromium_distinguishes_a_disconnect_after_its_first_reply(self):
        observed = self.required_browser(r'''
const { createReadStream, writeSync } = require("node:fs");
const commands = createReadStream(null, { fd: 3, encoding: "utf8" });
let input = "";
commands.on("data", chunk => {
  input += chunk;
  const end = input.indexOf("\0");
  if (end === -1) return;
  const command = JSON.parse(input.slice(0, end));
  input = input.slice(end + 1);
  if (command.method === "Target.createTarget") {
    writeSync(4, JSON.stringify({ id: command.id, result: { targetId: "fictional-target" } }) + "\0");
  } else {
    process.exit(24);
  }
});
''')
        self.assertIn(
            "Chromium audit failed at Target.attachToTarget (exit 24): DevTools connection closed.",
            observed,
        )

    def test_unclassified_renderer_exception_preserves_only_requested_location(self):
        report = self.required_browser(r'''
const { createReadStream, writeSync } = require("node:fs");
let input = "";
createReadStream(null, { fd: 3, encoding: "utf8" }).on("data", chunk => {
  input += chunk;
  let end;
  while ((end = input.indexOf("\0")) !== -1) {
    const { id, method, params } = JSON.parse(input.slice(0, end));
    input = input.slice(end + 1);
    let result = {};
    if (method === "Page.getResourceContent") result = { content: "<title>Fictional page</title>" };
    if (method === "Runtime.evaluate") {
      result = params.expression.startsWith("window.auditServerPage")
        ? { result: {}, exceptionDetails: { exception: { description: "Error: Fictional rendering note." } } }
        : { result: { value: true } };
    }
    writeSync(4, JSON.stringify({ id, result }) + "\0");
    if (method === "Browser.close") process.exit(0);
  }
});
''', member_report=True)
        self.assertEqual(report, {
            "browserErrors": [{"pageIndex": 0, "width": 1280, "message": "Native Chromium audit failed."}],
            "failures": [],
        })

    def test_linux_uses_the_normal_process_model_and_browser_sandbox(self):
        node = shutil.which("node")
        self.assertIsNotNone(node, "Node is required to check the Chromium arguments")
        arguments = subprocess.check_output(
            [node, "--input-type=module", "-e",
             "import {chromiumPlatformArguments} from './src/a11y.chromium.mjs';"
             "console.log(JSON.stringify(['linux','darwin'].map(chromiumPlatformArguments)));"],
            cwd=WEB, text=True, timeout=10,
        )
        self.assertEqual(
            json.loads(arguments), [[], ["--single-process", "--no-zygote", "--no-sandbox"]]
        )


class ServerAccessibilityPages(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ, {"SPINE_TENANT_ID": FIXTURE_ID}))
        self.client = self.enterContext(TestClient(api.app, base_url="http://example.edu"))
        self.conn = MagicMock()
        self.conn.__enter__.return_value = self.conn
        self.cursor = self.conn.cursor.return_value.__enter__.return_value
        self.connect = self.enterContext(patch.object(api, "_conn", return_value=self.conn))
        self.responses = {}

    @property
    def pages(self):
        return {name: response.content.decode("utf-8") for name, response in self.responses.items()}

    def capture(self, name, response, status, *markers):
        self.assertEqual(response.status_code, status, name)
        self.assertTrue(is_html(response.headers["content-type"]), name)
        for marker in markers:
            self.assertIn(marker, response.text, name)
        self.assertNotIn(name, self.responses, f"Duplicate member-page fixture: {name}")
        self.responses[name] = response

    def receipt_pages(self):
        state = receipt_door.Status("received", FIXTURE_ID, PLACE, None)
        with (patch.object(receipt_door, "read", side_effect=lambda value, *_:
                           FIXTURE_ID if value == RECEIPT else None),
              patch.object(receipt_door, "status", return_value=state) as read_status,
              patch.object(api.appeal, "submit_appeal", return_value={"disposition": "appealed"}) as submit):
            self.capture("receipt status", self.client.get(f"/r/{RECEIPT}"), 200,
                         PLACE, "for=why", "id=why", "<button type=submit>")
            self.capture("receipt contest empty", self.client.post(f"/r/{RECEIPT}", data={"why": ""}),
                         422, PLACE, "id=why")
            submit.assert_not_called()
            read_status.return_value = state._replace(contests=(REPLY,))
            self.capture("receipt contest accepted",
                         self.client.post(f"/r/{RECEIPT}", data={"why": REPLY}), 200,
                         REPLY, "id=why")
            self.assertEqual(submit.call_args.kwargs["words"], REPLY)
            another = "The fictional ramp sign is also difficult to read."
            read_status.return_value = state._replace(contests=(REPLY, another))
            self.capture("receipt with two contests", self.client.get(f"/r/{RECEIPT}"), 200,
                         REPLY, another, "id=contests", "aria-labelledby=contests")
            for key in (*receipt_door.DRAFTS, "returned"):
                if key == "received":
                    continue
                read_status.return_value = state._replace(key=key, role="Fictional facilities desk")
                sentence = (receipt_door.REENTERED_TRIAGE if key == "returned" else
                            receipt_door.SEATED.get(key, receipt_door.DRAFTS[key])
                            .replace("{place}", PLACE).replace("{owner role}", "Fictional facilities desk"))
                self.capture(f"receipt {key}", self.client.get(f"/r/{RECEIPT}"), 200,
                             html.escape(sentence), "id=why")
            read_status.return_value = state._replace(place=None)
            self.capture("receipt missing place", self.client.get(f"/r/{RECEIPT}"), 200,
                         html.escape(receipt_door.DRAFTS["received"]), "id=why")
            self.capture("receipt refused", self.client.get("/r/fictional-unknown"), 404,
                         html.escape(receipt_door.REFUSED))
            self.connect.side_effect = psycopg.OperationalError("fictional storage outage")
            try:
                self.capture("receipt unavailable", self.client.get(f"/r/{RECEIPT}"), 503,
                             html.escape(receipt_door.UNAVAILABLE))
            finally:
                self.connect.side_effect = None

        with (patch.object(receipt_door, "read", side_effect=lambda value, _, domain=None:
                           FIXTURE_ID if value == APPEAL and domain == receipt_door.APPEAL_DOMAIN else None),
              patch.object(receipt_door, "appeal_said", return_value=REPLY)):
            self.capture("unanchored appeal receipt", self.client.get(f"/r/{APPEAL}"), 200,
                         REPLY, html.escape(receipt_door.ANYONE_WITH_THE_APPEAL_LINK))
            self.assertNotIn("<form", self.pages["unanchored appeal receipt"])

        with (patch.object(receipt_door, "read", return_value=FIXTURE_ID),
              patch.object(receipt_door, "status", return_value=state),
              patch.object(api, "tripwire_hit", return_value=True),
              patch.object(api, "_seal_deflection") as seal,
              patch.object(api.appeal, "submit_appeal") as submit):
            for queued in (False, True):
                submit.return_value = {"disposition": "queued" if queued else "appealed"}
                name = "queued" if queued else "admitted"
                marker = receipt_door.CONTEST_QUEUED if queued else receipt_door.CONTEST_RECEIVED
                self.capture(f"receipt emergency contest {name}",
                             self.client.post(f"/r/{RECEIPT}", data={"why": REPLY}), 200,
                             html.escape(receipt_door.DEFLECTION_HEADING), html.escape(marker))
            seal.assert_called_once()

        with patch.object(api.appeal, "submit_appeal", side_effect=api.appeal.NotYours):
            self.capture("report API appeal refusal", self.client.post("/api/reports", json={
                "content_text": REPLY, "appeal": {"receipt": RECEIPT},
            }), 404, html.escape(receipt_door.REFUSED))

    def notice_pages(self):
        now = datetime(2026, 11, 22, 12, tzinfo=timezone.utc)
        def delivery(expiry, state):
            return (FIXTURE_ID, "Fictional facilities desk", expiry, state,
                    "Fictional reviewer", now, FIXTURE_ID)

        with (patch.object(api, "datetime", wraps=datetime) as clock,
              patch.object(api, "_record_fetch", return_value=True) as record):
            clock.now.return_value = now
            self.cursor.fetchone.return_value = delivery(now + timedelta(days=1), "notice_active")
            self.capture("notice active", self.client.get(f"/n/{FIXTURE_ID}"), 200,
                         "<h1>Campus notice</h1>", "This notice is valid until")
            record.assert_called_once()
            self.cursor.fetchone.return_value = delivery(now - timedelta(days=1), "notice_active")
            self.capture("notice expired", self.client.get(f"/n/{FIXTURE_ID}"), 200,
                         "This notice has expired")
            record.assert_called_once()
            for state, message in (*api.OVER_STATES.items(), ("unknown", api.UNKNOWN_STATE)):
                self.cursor.fetchone.return_value = delivery(now + timedelta(days=1), state)
                self.capture(f"notice state {state}", self.client.get(f"/n/{FIXTURE_ID}"),
                             200, html.escape(message))
            record.assert_called_once()

        # The first lookup misses a delivery and the actual ride-back renderer
        # reads the fictional ask from its own persistence boundary.
        leaf = next(iter(ride_back.QUESTIONS))
        self.cursor.fetchone.side_effect = [None, (FIXTURE_ID, FIXTURE_ID, leaf)]
        try:
            with (patch.object(ride_back, "assert_session_tenant"),
                  patch.object(ride_back, "receivable", return_value=(True, None)),
                  patch.object(ride_back, "_place_of", return_value=PLACE)):
                self.capture("notice reply form", self.client.get(f"/n/{FIXTURE_ID}"), 200,
                             "<legend>", PLACE,
                             *(f"formaction='/n/{FIXTURE_ID}/{word}'" for word in ride_back.BUTTONS))
        finally:
            self.cursor.fetchone.side_effect = None

        with patch.object(ride_back, "answer", side_effect=[True, False]) as answer:
            self.capture("notice reply recorded", self.client.post(f"/n/{FIXTURE_ID}/no"), 200,
                         html.escape(ride_back.THANKS))
            refused = self.client.post(f"/n/{FIXTURE_ID}/no")
            self.assertEqual((refused.status_code, refused.json()), (404, {"detail": "no such notice page"}))
            self.assertEqual(answer.call_args.kwargs["word"], "no")

    def email_pages(self):
        stopped = False

        def store(_cursor, *, record, **_values):
            nonlocal stopped
            if stopped:
                return False
            stopped = record
            return True

        with (patch.object(api, "read_email_stop_token", return_value=FIXTURE_ID),
              patch.object(api, "assert_session_tenant"),
              patch.object(api, "stop_email_by_link", side_effect=store)):
            self.capture("email opt-out confirmation", self.client.get(f"/stop-email/{STOP}"), 200,
                         "<h1>Stop routine email</h1>", "<form method=post>", "Opening this page changed nothing")
            self.assertFalse(stopped)
            self.capture("email opt-out recorded", self.client.post(f"/stop-email/{STOP}"), 200,
                         "<h1>Routine email stopped</h1>")
            self.assertTrue(stopped)
            refused = self.client.get(f"/stop-email/{STOP}")
            self.assertEqual((refused.status_code, refused.json()), (404, {"detail": api.EMAIL_STOP_REFUSED}))

    def collect(self):
        self.receipt_pages()
        self.notice_pages()
        self.email_pages()
        missing = KNOWN_MEMBER_PAGES.difference(self.responses)
        self.assertFalse(missing, f"Missing known member pages: {sorted(missing)}")

    def test_server_mount_serves_the_same_shell_for_every_spa_entry(self):
        shell = (WEB / "index.html").read_bytes()
        with TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            (root / "index.html").write_bytes(shell)
            app = FastAPI()
            api.mount_console(app, root)
            self.assertTrue(any(
                route.path == "/{spa_path:path}" and route.methods == {"GET"}
                for route in iter_route_contexts(app.routes)
            ))
            with TestClient(app, base_url="https://example.edu") as client:
                for path in ("/", "/emergency-help", "/console", "/n/malformed/link", "/missing"):
                    with self.subTest(path=path):
                        response = client.get(path)
                        self.assertEqual(response.status_code, 200)
                        self.assertTrue(is_html(response.headers["content-type"]))
                        self.assertEqual(response.content, shell)
                for path in ("/api/missing", "/webhooks/missing"):
                    refused = client.get(path)
                    self.assertEqual(refused.status_code, 404)
                    self.assertTrue(refused.headers["content-type"].startswith("application/json"))

    def test_campus_sign_in_start_and_return_are_redirects_with_json_failures(self):
        prefix = "/api/console/session"
        provider = session.oidc.Provider(ISSUER, "fictional-console", "fictional-client")
        discovery = {"authorization_endpoint": f"{ISSUER}/authorize"}
        operator = session.WitnessedOperator(
            operator_id=FIXTURE_ID, tenant_id=FIXTURE_ID, handle="fictional-operator",
            display_name="Fictional Operator", campus="Fictional Campus", seat="dean")
        with (TestClient(api.app, base_url="https://example.edu", follow_redirects=False) as client,
              patch.object(session, "_secret", return_value=b"fictional-accessibility-cookie-fixture"),
              patch.dict(os.environ, {"SPINE_OIDC_REDIRECT_URI": ""}),
              patch.object(session.oidc, "provider", return_value=provider) as configured,
              patch.object(session.oidc, "required", return_value=False) as required,
              patch.object(session.oidc, "discover", return_value=discovery) as discover,
              patch.object(session.oidc, "exchange_code", return_value="fictional-id-result") as exchange,
              patch.object(session.oidc, "fetch_jwks", return_value={}),
              patch.object(session.oidc, "validate_id_token", return_value="fictional-subject"),
              patch.object(session, "_resolve_by_subject", return_value=operator),
              patch.object(session, "_resolve_operator", return_value=operator) as seat):
            retired = client.post(f"{prefix}/login", json={"handle": "fictional", "password": "fictional"})
            self.assertEqual((retired.status_code, retired.json()),
                             (410, {"detail": session._PASSWORD_RETIRED.detail}))
            start = client.get(f"{prefix}/oidc/start")
            self.assertEqual(start.status_code, 307)
            target = urlsplit(start.headers["location"])
            self.assertEqual(f"{target.scheme}://{target.netloc}", ISSUER)
            query = parse_qs(target.query)
            self.assertEqual(query["redirect_uri"], [f"https://example.edu{prefix}/oidc/callback"])
            self.assertIn(session.OIDC_FLOW_COOKIE, client.cookies)

            missing = client.get(f"{prefix}/oidc/callback", params={"state": query["state"][0]})
            self.assertEqual((missing.status_code, missing.json()),
                             (401, {"detail": session._OIDC_REFUSED.detail}))
            exchange.assert_not_called()

            returned = client.get(f"{prefix}/oidc/callback", params={
                "state": query["state"][0], "code": "fictional-code",
            })
            self.assertEqual((returned.status_code, returned.headers["location"]),
                             (303, session.OIDC_LANDING))
            self.assertIn(session.SESSION_COOKIE, client.cookies)
            self.assertNotIn(session.OIDC_FLOW_COOKIE, client.cookies)
            exchange.assert_called_once()
            who = client.get(f"{prefix}/whoami")
            self.assertEqual(who.status_code, 200)
            self.assertEqual(who.json()["operator_id"], FIXTURE_ID)
            seat.assert_called_once_with(FIXTURE_ID, FIXTURE_ID)

            discover.side_effect = session.oidc.IssuerMismatch("fictional mismatch")
            mismatch = client.get(f"{prefix}/oidc/start")
            self.assertEqual((mismatch.status_code, mismatch.json()),
                             (503, {"detail": session._IDP_ISSUER_MISMATCH.detail}))
            discover.side_effect = OSError("fictional provider unavailable")
            inaccessible = client.get(f"{prefix}/oidc/start")
            self.assertEqual((inaccessible.status_code, inaccessible.json()),
                             (503, {"detail": session._IDP_UNREACHABLE.detail}))

            configured.return_value = None
            for required_flag, detail in ((False, session._NO_IDP.detail),
                                          (True, session._OIDC_MISCONFIGURED.detail)):
                required.return_value = required_flag
                for endpoint in ("start", "callback"):
                    refusal = client.get(f"{prefix}/oidc/{endpoint}")
                    self.assertEqual((refusal.status_code, refusal.json()), (503, {"detail": detail}))

    def test_member_routes_serve_the_html_used_in_the_accessibility_audit(self):
        self.collect()

    def test_member_route_accessibility_in_chromium(self):
        self.collect()
        node = shutil.which("node")
        self.assertIsNotNone(node, "Node is required to run the accessibility audit")
        # 62 real document audits share a browser. Leave room for them on the
        # two-core hosted fast runner, while bounding both the process and CDP calls.
        try:
            run = subprocess.run(
                [node, "src/a11y.chromium.mjs", "--server", "--member-report"],
                input=json.dumps(self.pages), cwd=WEB, encoding="utf-8", capture_output=True,
                timeout=150,
            )
        except subprocess.TimeoutExpired:
            with self.subTest(stage="native member audit", deadline_seconds=150):
                self.fail("The complete native member audit exceeded its deadline")
            return
        # The native reporter screens rule IDs, runtime failures and cleanup separately.
        # Keep one subtest per finding; neither browser stderr nor DOM selectors belong here.
        try:
            result = json.loads(run.stdout)
        except json.JSONDecodeError:
            self.fail(f"Native member audit returned no readable report (exit {run.returncode})")
        if "unavailable" in result and not run.returncode:
            self.skipTest(result["unavailable"])
        if run.returncode:
            surfaces = list(self.responses)
            for diagnostic in result.get("browserErrors") or [f"exit {run.returncode}"]:
                if isinstance(diagnostic, dict):
                    index, width = diagnostic["pageIndex"], diagnostic["width"]
                    if type(index) is int and 0 <= index < len(surfaces) and width in (1280, 320):
                        diagnostic = f"{surfaces[index]} at {width}: {diagnostic['message']}"
                    else:
                        diagnostic = "Unrecognized native audit page or width."
                with self.subTest(browser_error=diagnostic):
                    self.fail("Native member audit failed")
        for finding in result["failures"]:
            surface, width = finding["surface"], finding["width"]
            if surface not in self.responses or width not in (1280, 320):
                with self.subTest(evidence="member finding belongs to a requested page and width"):
                    self.fail("Unexpected member page or width")
                continue
            issue = f"{surface} at {width} {finding['kind']}: {finding['detail']}"
            with self.subTest(member_accessibility=issue):
                self.fail(issue)
        if run.returncode:
            return
        self.assertEqual(list(result["pages"]), list(self.responses))
        expected = [(name, width, hashlib.sha256(response.content).hexdigest())
                    for name, response in self.responses.items() for width in (1280, 320)]
        observed = [(row["surface"], row["width"], row["sha256"]) for row in result["observations"]]
        with self.subTest(evidence="served body SHA-256 at each width"):
            self.assertEqual(observed, expected)
        print(result["diagnostics"])


if __name__ == "__main__":
    unittest.main()
