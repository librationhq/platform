"""Accessibility inputs from the served member routes, with fictional storage."""
import functools
import hashlib
import html
import json
import os
import pathlib
import re
import shutil
import signal
import subprocess
import time
import unittest
from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import datetime, timedelta, timezone
from tempfile import TemporaryDirectory
from unittest.mock import MagicMock, patch
from urllib.parse import parse_qs, unquote, urlsplit

import psycopg
from fastapi import APIRouter, FastAPI
from fastapi.datastructures import DefaultPlaceholder
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.routing import APIRoute, RouteContext, iter_route_contexts
from fastapi.testclient import TestClient
from starlette.routing import Mount, get_route_path

from packages.spine import record_requests, ride_back
from packages.spine.api import app as api
from packages.spine.api import ask_door, console_api, oncall_roster, receipt_door, session
from packages.spine.tests.accessibility_browser_fixtures import (
    ANSWERS,
    COLD_RUNNER_BROWSER_DEADLINES,
    COLD_RUNNER_COMMAND_DEADLINE,
    COLD_RUNNER_COMMAND_DEADLINE_MS,
    COLD_RUNNER_VERSION_DEADLINE,
    COLD_RUNNER_VERSION_DEADLINE_MS,
    COMMAND_DEADLINE_VARIABLE,
    EXITS_3,
    KILLED,
    LAUNCHED,
    NEVER_ANSWERS,
    NO_VERSION,
    SLOW,
    SLOW_FICTIONAL_AUDIT_BROWSER,
    STARTED,
    VERSION_DEADLINE_VARIABLE,
    WEB,
    alive,
)

FIXTURE_ID = "20000000-0000-4000-8000-000000000054"
RECEIPT = "fictional-accessibility-receipt"
STOP = "fictional-accessibility-email-link"
PLACE = "Fictional north ramp"
REPLY = "The fictional ramp light is still out."
APPEAL = "fictional-accessibility-appeal-receipt"
ASK_TOKEN = "a" * record_requests.TOKEN_LENGTH
ISSUER = "https://campus-login.example.edu"


# Named responses from the 32 receipt/notice/email states (including
# dispatch_expired) plus the 8 `/ask` member-door states (40 pages / 80 audits).
KNOWN_MEMBER_PAGES = {
    "receipt status", "receipt contest empty", "receipt contest accepted", "receipt with two contests",
    "receipt unrouted", "receipt routed", "receipt done", "receipt closed_verified",
    "receipt closed_unverified", "receipt not_campus", "receipt reopened", "receipt unknown",
    "receipt returned", "receipt missing place", "receipt refused", "receipt unavailable",
    "unanchored appeal receipt", "receipt emergency contest admitted", "receipt emergency contest queued",
    "report API appeal refusal", "notice active", "notice expired", "notice state notice_resolved",
    "notice state expired", "notice state withdrawn", "notice state rejected",
    "notice state dispatch_expired", "notice state unknown",
    "notice reply form", "notice reply recorded", "email opt-out confirmation", "email opt-out recorded",
    "ask form", "ask empty refusal", "ask filed", "ask emergency filed",
    "ask status waiting", "ask refused", "ask report empty refusal", "ask report sent",
}


AUDIT_DEADLINE_SECONDS = 150
TERMINATION_GRACE_SECONDS = 4

_UNKNOWN_STEP = "unknown"
_MEMBER_AUDIT_FAILURE_SUFFIXES = frozenset({
    "no_failures",
    "timeout",
    "browser_error",
    "accessibility_finding",
    "sha256_mismatch",
    "collect_failed",
    "node_required",
    "report_json_decode",
    "pages_mismatch",
    "multiple_failures",
    "unknown_failure",
})
_MOUNTED_CONSOLE_AUDIT_STEPS = frozenset({
    "mounted_console_setup",
    "console_route_mounted",
    "member_routes_exclude_console",
    "spa_request",
    "spa_status",
    "spa_html_content_type",
    "spa_shell_bytes",
    "fake_browser_setup",
    "html_audit_run",
    "html_audit_no_errors",
    "html_audit_no_failures",
    "html_audit_known_pages",
    "browser_audit_run",
    "browser_audit_not_skipped",
    "browser_audit_no_errors",
    *(f"browser_audit_{suffix}" for suffix in _MEMBER_AUDIT_FAILURE_SUFFIXES),
    "tempdir_cleanup",
})
_MEMBER_AUDIT_STEPS = frozenset({
    "collect_member_pages",
    "node_required",
    "driver_run",
    "report_json_decode",
    "pages_match",
})
_NOT_RENDERED_CHECK_STEPS = frozenset({
    "visible_audit_run",
    "visible_no_errors",
    *(f"visible_{suffix}" for suffix in _MEMBER_AUDIT_FAILURE_SUFFIXES),
    "hidden_audit_run",
    "hidden_no_errors",
    "hidden_failed",
    "hidden_not_rendered_message",
    "blank_audit_run",
    "blank_no_errors",
    "blank_failed",
    "blank_not_rendered_message",
})
_OUTER_TIMEOUT_STEPS = frozenset({
    "node_required",
    "sigterm_fixture_setup",
    "sigterm_audit_run",
    "sigterm_audit_no_errors",
    "sigterm_audit_single_failure",
    "sigterm_audit_deadline_message",
    "sigterm_browser_pid_file_exists",
    "sigterm_browser_pid_read",
    "sigterm_browser_reaped",
    "sigterm_browser_fallback_kill",
    "sigterm_profile_dir_removed",
    "sigkill_driver_timeout_raised",
    "sigkill_helper_pid_file_exists",
    "sigkill_helper_pid_read",
    "sigkill_helper_reaped",
    "sigkill_helper_fallback_kill",
    "tempdir_cleanup",
})


class _StepFailed(Exception):
    """Internal control-flow sentinel to stop fail-fast after a recorded subTest step failure."""


@contextmanager
def _browser_test_step(case: unittest.TestCase, step: str, allowed: frozenset[str]):
    token = step if isinstance(step, str) and step in allowed else _UNKNOWN_STEP
    failed = False
    skipped = None
    with case.subTest(step=token):
        try:
            yield
        except unittest.SkipTest as exc:
            skipped = exc
        except Exception:
            failed = True
            raise
    if skipped is not None:
        raise skipped
    if failed:
        raise _StepFailed()


@contextmanager
def _step_tempdir(case: unittest.TestCase, prefix: str, setup_step: str, allowed: frozenset[str]):
    with _browser_test_step(case, setup_step, allowed):
        tmpdir = TemporaryDirectory(prefix=prefix)
    try:
        yield pathlib.Path(tmpdir.name)
    finally:
        try:
            with _browser_test_step(case, "tempdir_cleanup", allowed):
                tmpdir.cleanup()
        except _StepFailed:
            pass


def _with_fail_fast_steps(method):
    @functools.wraps(method)
    def wrapper(self, *args, **kwargs):
        try:
            return method(self, *args, **kwargs)
        except _StepFailed:
            return None
        except unittest.SkipTest:
            raise
        except Exception:
            with self.subTest(step=_UNKNOWN_STEP):
                raise

    return wrapper


def _classify_single_member_audit_failure(test: object) -> str:
    params = getattr(test, "params", None)
    if not isinstance(params, Mapping):
        return "unknown_failure"
    if params.get("stage") == "native member audit":
        return "timeout"
    if "browser_error" in params:
        return "browser_error"
    if "member_accessibility" in params:
        return "accessibility_finding"
    evidence = params.get("evidence")
    if evidence == "served body SHA-256 at each width":
        return "sha256_mismatch"
    if evidence == "member finding belongs to a requested page and width":
        return "accessibility_finding"
    step = params.get("step")
    if step == "collect_member_pages":
        return "collect_failed"
    if step == "node_required":
        return "node_required"
    if step == "report_json_decode":
        return "report_json_decode"
    if step == "pages_match":
        return "pages_mismatch"
    return "unknown_failure"


def _member_audit_failure_step(prefix: str, failures) -> str:
    if not failures:
        return f"{prefix}_no_failures"
    try:
        categories = {_classify_single_member_audit_failure(test) for test, _trace in failures}
    except (TypeError, ValueError):
        return f"{prefix}_unknown_failure"
    suffix = next(iter(categories)) if len(categories) == 1 else "multiple_failures"
    return f"{prefix}_{suffix}"


def _signal_process_group(pid: int, sig: int) -> None:
    if hasattr(os, "killpg"):
        try:
            os.killpg(pid, sig)
            return
        except ProcessLookupError:
            return
    try:
        os.kill(pid, sig)
    except ProcessLookupError:
        pass


def _run_member_audit_driver(
    command: list[str],
    *,
    payload: str,
    env: dict[str, str],
    timeout: float = AUDIT_DEADLINE_SECONDS,
    grace_seconds: float = TERMINATION_GRACE_SECONDS,
) -> subprocess.CompletedProcess[str]:
    proc = subprocess.Popen(
        command,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd=WEB,
        encoding="utf-8",
        env=env,
        start_new_session=True,
    )
    try:
        stdout, stderr = proc.communicate(input=payload, timeout=timeout)
        return subprocess.CompletedProcess(command, proc.returncode, stdout, stderr)
    except subprocess.TimeoutExpired:
        _signal_process_group(proc.pid, signal.SIGTERM)
        try:
            proc.communicate(timeout=grace_seconds)
        except subprocess.TimeoutExpired:
            _signal_process_group(proc.pid, signal.SIGKILL)
            proc.communicate()
        else:
            _signal_process_group(proc.pid, signal.SIGKILL)
        raise
    except BaseException:
        _signal_process_group(proc.pid, signal.SIGKILL)
        proc.communicate()
        raise


def is_html(media_type: str | None) -> bool:
    return bool(media_type and media_type.split(";", 1)[0].strip().lower() == "text/html")


def live_html_declarations(route: RouteContext) -> tuple[bool, set[str]]:
    response = route.response_class
    if isinstance(response, DefaultPlaceholder):
        response = response.value
    primary_html = is_html(response.media_type)
    statuses = {str(status) for status, details in route.responses.items()
                if any(is_html(media) for media in (details.get("content") or {}))}
    if primary_html and route.status_code is not None:
        statuses.add(str(route.status_code))
    return primary_html, statuses


def schema_objects(schema: dict, node: object) -> Iterator[dict]:
    # Only follow pointers into this already-generated schema. No remote
    # references are loaded, and a repeated pointer stops the walk.
    seen = set()
    while isinstance(node, dict):
        yield node
        ref = node.get("$ref")
        if not isinstance(ref, str) or not ref.startswith("#/") or ref in seen:
            return
        seen.add(ref)
        node = schema
        for part in unquote(ref[2:]).split("/"):
            if not isinstance(node, dict):
                return
            node = node.get(part.replace("~1", "/").replace("~0", "~"))


def schema_html_statuses(schema: dict, path: str | None, method: str) -> set[str]:
    path_item = schema.get("paths", {}).get(path)
    statuses = set()
    for item in schema_objects(schema, path_item):
        operation = item.get(method.lower()) or {}
        for status, response in (operation.get("responses") or {}).items():
            for resolved in schema_objects(schema, response):
                if any(is_html(media_type) for media_type in (resolved.get("content") or {})):
                    statuses.add(str(status))
    return statuses


def html_route_inventory(app: FastAPI) -> tuple[set[tuple[str, str]], set[tuple[str, str, int]]]:
    # Use the same effective document the openapi.json handler publishes,
    # including the app's own schema augmentation. Keep live declarations
    # as well so hidden-from-schema routes retain their coverage.
    schema = app.openapi()
    routes = set()
    responses = set()
    for route in iter_route_contexts(app.routes):
        if not isinstance(route.original_route, APIRoute) or route.path is None:
            continue
        for method in route.methods or ():
            # OpenAPI paths omit converter types and use lower-case verbs.
            # Keep the actual registered path in the fixture census.
            statuses = schema_html_statuses(schema, route.path_format, method)
            # Hidden routes can also explicitly declare an HTML status.
            primary_html, live_statuses = live_html_declarations(route)
            statuses.update(live_statuses)
            if primary_html or statuses:
                routes.add((method, route.path))
            # A range or default still enrolls the route, but only an
            # explicit HTTP status names one concrete response to capture.
            responses.update(
                (method, route.path, int(status))
                for status in statuses
                if re.fullmatch(r"[1-5][0-9]{2}", status)
            )
    return routes, responses


class ResolvedAccessibilityRoutes(unittest.TestCase):
    def test_redirect_to_a_mounted_member_app_enrolls_the_app_that_served_the_form(self):
        reviewed, other, host = FastAPI(), FastAPI(), FastAPI()
        router = APIRouter()

        @router.get("/directions", response_class=HTMLResponse)
        def directions():
            return "<title>Member directions</title>"

        @host.post("/start/{campus}")
        def start(campus: str):
            return RedirectResponse(f"/{campus}/directions", status_code=303)

        for campus, app in (("east", reviewed), ("west", other)):
            app.include_router(router)
            host.mount(f"/{campus}", app)

        with MemberRouteClient(host, base_url="http://example.edu") as client:
            for campus in ("east", "west"):
                with self.subTest(campus=campus):
                    response = client.post(f"/start/{campus}")
                    self.assertEqual([hop.status_code for hop in response.history], [303])

                    class MountedForm(ServerAccessibilityPages):
                        def collect(self):
                            self.capture("directions", response, 200, "Member directions")
                            self.require_enrollment(set())

                    case = MountedForm("test_member_routes_serve_the_html_used_in_the_accessibility_audit")
                    with patch.object(api, "app", reviewed):
                        result = case.run()
                    self.assertEqual(result.errors, [])
                    self.assertEqual(result.wasSuccessful(), campus == "east", result.failures)

    def test_published_local_references_resolve_for_the_live_path_and_method(self):
        app = FastAPI()
        router = APIRouter()
        path = "/fictional/directions/7"
        schema_path = "/fictional/directions/{card}"
        response_ref = "#/components/responses/DirectionsHelp"
        item_ref = "#/components/pathItems/Directions"

        @router.get("/directions/{card:int}", openapi_extra={"responses": {"406": {"$ref": response_ref}}})
        def directions(card: int):
            return HTMLResponse("<title>Directions help</title>", status_code=406,
                                media_type="Text/HTML; charset=UTF-8")

        @router.post("/directions/{card:int}")
        def acknowledge(card: int):
            return {"card": card}

        app.include_router(router, prefix="/fictional")

        def openapi():
            original = FastAPI.openapi(app)
            return {
                **original,
                "components": {
                    **original.get("components", {}),
                    "responses": {
                        "DirectionsHelp": {"description": "Fictional help",
                                           "content": {"TEXT/HTML; charset=UTF-8": {}}},
                    },
                    "pathItems": {"Directions": original["paths"][schema_path]},
                },
                "paths": {**original["paths"], schema_path: {"$ref": item_ref}},
            }

        app.openapi = openapi
        with TestClient(app, base_url="http://example.edu") as client:
            served = client.get("/openapi.json").json()
            self.assertEqual(served["paths"][schema_path]["$ref"], item_ref)
            self.assertEqual(
                served["components"]["pathItems"]["Directions"]["get"]["responses"]["406"]["$ref"],
                response_ref,
            )
            reply = client.get(path)
            self.assertEqual(reply.status_code, 406)
            self.assertTrue(is_html(reply.headers["content-type"]))
            self.assertEqual(client.post(path).json(), {"card": 7})
        registered = "/fictional/directions/{card:int}"
        self.assertEqual(
            html_route_inventory(app), ({("GET", registered)}, {("GET", registered, 406)})
        )

    def test_existing_receipt_needs_a_fixture_for_a_new_published_html_status(self):
        app = FastAPI()
        path = "/r/{receipt}"
        alternative = {"description": "Fictional directions help", "content": {"text/html": {}}}

        @app.get(path, response_class=HTMLResponse, responses={406: alternative})
        def receipt(receipt: str, need_help: bool = False):
            if need_help:
                return HTMLResponse(
                    '<title>Directions help</title><label for="note">Directions note</label><input id="note">',
                    status_code=406,
                )
            return api.report_read(receipt)

        # The normal receipt declaration is hidden from OpenAPI. Register
        # this fictional case first so its extra state is served at the
        # same already-enrolled path while the usual receipt fixtures run.
        app.router.routes.extend(api.app.routes)
        with TestClient(app, base_url="http://example.edu") as client:
            operation = client.get("/openapi.json").json()["paths"][path]["get"]
            self.assertIn("text/html", operation["responses"]["200"]["content"])
            self.assertIn("text/html", operation["responses"]["406"]["content"])
            extra = client.get(f"/r/{RECEIPT}", params={"need_help": True})
            self.assertEqual(extra.status_code, 406)
            self.assertTrue(is_html(extra.headers["content-type"]))

        check = "test_member_routes_serve_the_html_used_in_the_accessibility_audit"
        original = ServerAccessibilityPages(check)

        class WithDirectionsHelp(ServerAccessibilityPages):
            def receipt_pages(self):
                super().receipt_pages()
                self.capture("receipt directions help", self.client.get(
                    f"/r/{RECEIPT}", params={"need_help": True}
                ), 406, '<label for="note">Directions note</label>')

        complete = WithDirectionsHelp(check)
        with patch.object(api, "app", app):
            missing = original.run()
            covered = complete.run()
        self.assertEqual(missing.errors, [])
        self.assertEqual(len(missing.failures), 1, "The old 200 fixture credited the new 406 page")
        self.assertIn("('GET', '/r/{receipt}', 406)", missing.failures[0][1])
        self.assertTrue(covered.wasSuccessful(), covered.failures + covered.errors)
        self.assertEqual(set(complete.pages) - set(original.pages), {"receipt directions help"})

    def test_published_status_ranges_enroll_the_route_without_naming_a_fixture_status(self):
        app = FastAPI()
        path = "/fictional/directions"
        help_content = {"description": "Fictional help", "content": {"text/html": {}}}

        @app.get(path, openapi_extra={"responses": {"4XX": help_content, "default": help_content}})
        def directions(need_help: bool = False):
            if need_help:
                return HTMLResponse("<title>Directions help</title>", status_code=406)
            return {"state": "ready"}

        with TestClient(app, base_url="http://example.edu") as client:
            code_map = client.get("/openapi.json").json()["paths"][path]["get"]["responses"]
            self.assertIn("text/html", code_map["4XX"]["content"])
            self.assertIn("text/html", code_map["default"]["content"])
            self.assertEqual(client.get(path).json(), {"state": "ready"})
            self.assertEqual(client.get(path, params={"need_help": True}).status_code, 406)
        self.assertEqual(html_route_inventory(app), ({("GET", path)}, set()))

    def test_nested_prefixes_and_alternative_html_responses(self):
        app = FastAPI(openapi_url=None)
        outer = APIRouter(prefix="/member")
        inner = APIRouter()

        class DirectionsHTML(HTMLResponse):
            pass

        @inner.get("/directions", response_class=DirectionsHTML, include_in_schema=False)
        def directions():
            return "<title>Fictional directions</title>"

        @inner.post("/choice", responses={404: {"content": {"text/html": {}}}})
        def choice(show_page: bool = False):
            if show_page:
                return HTMLResponse("<title>Fictional choice help</title>", status_code=404)
            return {"state": "ready"}

        @inner.get("/status")
        def status():
            return {"state": "ready"}

        for branch in ("east", "west"):
            outer.include_router(inner, prefix=f"/{branch}")
        app.include_router(outer, prefix="/fictional")
        expected = set()
        with TestClient(app, base_url="http://example.edu") as client:
            for branch in ("east", "west"):
                base = f"/fictional/member/{branch}"
                html_get = client.get(f"{base}/directions")
                self.assertEqual(html_get.status_code, 200)
                self.assertTrue(is_html(html_get.headers["content-type"]))
                html_post = client.post(f"{base}/choice", params={"show_page": True})
                self.assertEqual(html_post.status_code, 404)
                self.assertTrue(is_html(html_post.headers["content-type"]))
                self.assertEqual(client.post(f"{base}/choice").json(), {"state": "ready"})
                self.assertEqual(client.get(f"{base}/status").json(), {"state": "ready"})
                expected.update({("GET", f"{base}/directions"), ("POST", f"{base}/choice")})
        self.assertEqual(
            html_route_inventory(app),
            (expected, {(method, path, 404) for method, path in expected if method == "POST"}),
        )

    def test_four_live_includes_resolve_to_their_public_json_entries(self):
        witnesses = {
            "/api/console/escalations": console_api.console_escalations,
            "/api/console/session/whoami": session.whoami,
            "/api/console/oncall/roster": oncall_roster.get_roster,
            "/api/console/pages/manual-required": oncall_roster.manual_required,
        }
        resolved = {
            route.path: route.endpoint
            for route in iter_route_contexts(api.app.routes)
            if "GET" in (route.methods or ())
        }
        with TestClient(api.app, base_url="http://example.edu") as client:
            for path, endpoint in witnesses.items():
                with self.subTest(path=path):
                    self.assertIs(resolved[path], endpoint)
                    response = client.get(path)
                    self.assertEqual(response.status_code, 401)
                    self.assertEqual(
                        response.headers["content-type"].split(";")[0], "application/json"
                    )


def _is_console_build_route(route) -> bool:
    if isinstance(route, APIRoute) and route.path == "/{spa_path:path}" and route.name == "console_spa":
        return True
    if isinstance(route, Mount) and route.path == "/assets" and route.name == "console-assets":
        return True
    return False


def campus_member_routes(app: FastAPI | None = None):
    """Copy the application's routes without the console build's catch-all mount."""
    source = api.app if app is None else app
    return [route for route in source.routes if not _is_console_build_route(route)]


class MemberRouteClient(TestClient):
    """Keep the serving application and route alongside the final response's bytes."""

    def __init__(self, app, **options):
        self.handled = ContextVar("member_audit_routes")

        async def record(scope, receive, send):
            await app(scope, receive, send)
            if scope["type"] == "http":
                # A mount can dispatch to a different app with its own route paths.
                self.handled.get().append((scope.get("app"), scope.get("route"), get_route_path(scope)))

        super().__init__(record, **options)

    def send(self, request, **options):
        routes = []
        token = self.handled.set(routes)
        try:
            response = super().send(request, **options)
        finally:
            self.handled.reset(token)
        # A redirect may have produced earlier responses in the same call.
        if routes:
            response.extensions["member_audit_route"] = routes[-1]
        return response


class ServerAccessibilityPages(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ, {"SPINE_TENANT_ID": FIXTURE_ID}))
        self.client = self.enterContext(MemberRouteClient(api.app, base_url="http://example.edu"))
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

    def ask_pages(self):
        short = record_requests.ref(FIXTURE_ID)
        with (patch.object(ask_door, "_conn", return_value=self.conn),
              patch.object(ask_door, "assert_session_tenant"),
              patch.object(record_requests, "fictional", return_value=True),
              patch.object(record_requests, "file_request", return_value=(ASK_TOKEN, FIXTURE_ID)) as filed,
              patch.object(record_requests, "her_state", side_effect=lambda _c, *, token, **_:
                           (short, "waiting") if token == ASK_TOKEN else None),
              patch.object(api, "submit_report", return_value={
                  "disposition": "admitted", "card_id": FIXTURE_ID, "report_id": FIXTURE_ID,
              }) as submit,
              patch.object(receipt_door, "token", return_value=RECEIPT)):
            self.capture("ask form", self.client.get("/ask"), 200,
                         html.escape(ask_door.ASK_DRAFTS["N-5"]), "for=words", "id=words", "<button type=submit>")
            self.capture("ask empty refusal", self.client.post("/ask", data={"words": ""}), 422,
                         html.escape(ask_door.WHY_EMPTY), "id=words")
            filed.assert_not_called()
            with patch.object(ask_door, "tripwire_hit", return_value=False):
                self.capture("ask filed", self.client.post("/ask", data={"words": REPLY}), 200,
                             short, f"/ask/{ASK_TOKEN}", html.escape(ask_door.ASK_DRAFTS["N-9"]))
            with patch.object(ask_door, "tripwire_hit", return_value=True):
                self.capture("ask emergency filed", self.client.post("/ask", data={"words": REPLY}), 200,
                             html.escape(receipt_door.DEFLECTION_HEADING), f"/ask/{ASK_TOKEN}",
                             html.escape(ask_door.CONTROL))
            self.capture("ask status waiting", self.client.get(f"/ask/{ASK_TOKEN}"), 200,
                         short, html.escape(ask_door.ASK_DRAFTS["N-10"]))
            self.capture("ask refused", self.client.get("/ask/fictional-unknown"), 404,
                         html.escape(ask_door.ASK_DRAFTS["N-12"]))
            self.capture("ask report empty refusal", self.client.post("/ask/report", data={"words": ""}), 422,
                         html.escape(ask_door.REPORT_REFUSED), 'href="/ask"')
            submit.assert_not_called()
            self.cursor.fetchone.return_value = ("none",)
            with patch.object(ask_door, "tripwire_hit", return_value=False):
                self.capture("ask report sent", self.client.post("/ask/report", data={"words": REPLY}), 200,
                             html.escape(ask_door.REPORT_SENT), f"/r/{RECEIPT}",
                             html.escape(ask_door.RECEIPT_LABEL))
            submit.assert_called_once()

    def collect(self):
        self.receipt_pages()
        self.notice_pages()
        self.email_pages()
        self.ask_pages()
        missing = KNOWN_MEMBER_PAGES.difference(self.responses)
        self.assertFalse(missing, f"Missing known member pages: {sorted(missing)}")
        # The report JSON endpoint also serves a hand-enrolled HTML refusal.
        self.require_enrollment({("POST", "/api/reports")})

    def require_enrollment(self, mixed_routes):
        declared, statuses = html_route_inventory(api.app)
        contexts = list(iter_route_contexts(api.app.routes))
        captured = set()
        for name, response in self.responses.items():
            method = response.request.method
            app, handler, path = response.extensions.get("member_audit_route", (None, None, None))
            self.assertIs(app, api.app, f"{name}: body was not served by the reviewed application")
            route = next((entry for entry in contexts
                          if isinstance(handler, APIRoute) and entry.original_route is handler
                          and method in (entry.methods or ()) and entry.path_regex.fullmatch(path)), None)
            self.assertIsNotNone(route, f"{name}: no registered {method} route for the served body")
            captured.add((method, route.path, response.status_code))
        self.assertSetEqual({(method, path) for method, path, _ in captured}, declared | mixed_routes)
        missing = statuses - captured
        self.assertFalse(missing, f"Published HTML responses need fixtures: {sorted(missing)}")

    def verify_served_by_reviewed_app(self):
        contexts = list(iter_route_contexts(api.app.routes))
        for name, response in self.responses.items():
            method = response.request.method
            app, handler, path = response.extensions.get("member_audit_route", (None, None, None))
            self.assertIs(app, api.app, f"{name}: body was not served by the reviewed application")
            route = next((entry for entry in contexts
                          if isinstance(handler, APIRoute) and entry.original_route is handler
                          and method in (entry.methods or ()) and entry.path_regex.fullmatch(path)), None)
            self.assertIsNotNone(route, f"{name}: no registered {method} route for the served body")

    @_with_fail_fast_steps
    def test_served_page_audit_works_when_console_build_is_mounted(self):
        with _browser_test_step(self, "mounted_console_setup", _MOUNTED_CONSOLE_AUDIT_STEPS):
            shell = (WEB / "index.html").read_bytes()
        fake_browser = (
            "#!/usr/bin/env node\n"
            "const { createReadStream, readFileSync, writeSync } = require('node:fs')\n"
            "const { fileURLToPath } = require('node:url')\n"
            "if (process.argv.includes('--version')) { console.log('Chromium 159.0.0.0'); process.exit(0) }\n"
            "let url = null, input = ''\n"
            "createReadStream(null, { fd: 3, encoding: 'utf8' }).on('data', chunk => {\n"
            "  input += chunk\n"
            "  let end\n"
            "  while ((end = input.indexOf('\\0')) !== -1) {\n"
            "    const { id, method, params } = JSON.parse(input.slice(0, end))\n"
            "    input = input.slice(end + 1)\n"
            "    let result = {}\n"
            "    if (method === 'Target.getTargets') {\n"
            "      result = { targetInfos: [{ targetId: 'fictional-target', type: 'page', url: 'about:blank' }] }\n"
            "    }\n"
            "    if (method === 'Target.createTarget') result = { targetId: 'fictional-target' }\n"
            "    if (method === 'Target.attachToTarget') result = { sessionId: 'fictional-session' }\n"
            "    if (method === 'Page.navigate') { url = params.url; result = { frameId: 'fictional-frame' } }\n"
            "    if (method === 'Page.getResourceContent') result = { content: readFileSync(fileURLToPath(url), 'utf8') }\n"
            "    if (method === 'Page.createIsolatedWorld') result = { executionContextId: 1 }\n"
            "    if (method === 'Runtime.evaluate') {\n"
            "      const call = /^window\\.auditServerPage\\((.*), (\\d+)\\)$/.exec(params.expression)\n"
            "      result = call ? { result: { value: { surface: JSON.parse(call[1]), width: Number(call[2]),\n"
            "        violations: [], incomplete: [], targetSize: 'passes', passes: 1, inapplicable: 0,\n"
            "        focus: { targets: 1, failures: [] }, horizontalOverflow: 0 } } } : { result: { value: true } }\n"
            "    }\n"
            "    writeSync(4, JSON.stringify({ id, result }) + '\\0')\n"
            "    if (method === 'Browser.close') process.exit(0)\n"
            "  }\n"
            "})\n"
        )
        with _step_tempdir(self, "libration-built-dist-", "mounted_console_setup", _MOUNTED_CONSOLE_AUDIT_STEPS) as root:
            with _browser_test_step(self, "mounted_console_setup", _MOUNTED_CONSOLE_AUDIT_STEPS):
                dist = root / "dist"
                (dist / "assets").mkdir(parents=True)
                (dist / "index.html").write_bytes(shell)
                (dist / "assets" / "fictional.js").write_text("export {}\n", encoding="utf-8")

                mounted = FastAPI()
                mounted.router.routes.extend(campus_member_routes())
                api.mount_console(mounted, dist)
            with _browser_test_step(self, "console_route_mounted", _MOUNTED_CONSOLE_AUDIT_STEPS):
                self.assertTrue(any(_is_console_build_route(route) for route in mounted.routes))
            with _browser_test_step(self, "member_routes_exclude_console", _MOUNTED_CONSOLE_AUDIT_STEPS):
                self.assertFalse(any(_is_console_build_route(route) for route in campus_member_routes(mounted)))
            with _browser_test_step(self, "spa_request", _MOUNTED_CONSOLE_AUDIT_STEPS):
                with TestClient(mounted, base_url="https://example.edu") as client:
                    spa = client.get("/console")
            with _browser_test_step(self, "spa_status", _MOUNTED_CONSOLE_AUDIT_STEPS):
                self.assertEqual(spa.status_code, 200)
            with _browser_test_step(self, "spa_html_content_type", _MOUNTED_CONSOLE_AUDIT_STEPS):
                self.assertTrue(is_html(spa.headers["content-type"]))
            with _browser_test_step(self, "spa_shell_bytes", _MOUNTED_CONSOLE_AUDIT_STEPS):
                self.assertEqual(spa.content, shell)

            with _browser_test_step(self, "fake_browser_setup", _MOUNTED_CONSOLE_AUDIT_STEPS):
                browser = root / "fictional-chromium"
                browser.write_text(fake_browser, encoding="utf-8")
                browser.chmod(0o700)
                env = {"LIBRATION_BROWSER_SHELL": str(browser), "LIBRATION_REQUIRE_BROWSER": "1"}
            with patch.object(api, "app", mounted), patch.dict(os.environ, env):
                with _browser_test_step(self, "html_audit_run", _MOUNTED_CONSOLE_AUDIT_STEPS):
                    html_case = ServerAccessibilityPages("test_member_routes_serve_the_html_used_in_the_accessibility_audit")
                    html_result = html_case.run()
                with _browser_test_step(self, "html_audit_no_errors", _MOUNTED_CONSOLE_AUDIT_STEPS):
                    self.assertEqual(html_result.errors, [])
                with _browser_test_step(self, "html_audit_no_failures", _MOUNTED_CONSOLE_AUDIT_STEPS):
                    self.assertEqual(html_result.failures, [])
                with _browser_test_step(self, "html_audit_known_pages", _MOUNTED_CONSOLE_AUDIT_STEPS):
                    self.assertTrue(KNOWN_MEMBER_PAGES.issubset(html_case.responses))

                with _browser_test_step(self, "browser_audit_run", _MOUNTED_CONSOLE_AUDIT_STEPS):
                    browser_case = ServerAccessibilityPages("test_member_route_accessibility_in_chromium")
                    browser_result = browser_case.run()
                with _browser_test_step(self, "browser_audit_not_skipped", _MOUNTED_CONSOLE_AUDIT_STEPS):
                    self.assertEqual(browser_result.skipped, [])
                with _browser_test_step(self, "browser_audit_no_errors", _MOUNTED_CONSOLE_AUDIT_STEPS):
                    self.assertEqual(browser_result.errors, [])
                browser_failure_step = _member_audit_failure_step("browser_audit", browser_result.failures)
                with _browser_test_step(self, browser_failure_step, _MOUNTED_CONSOLE_AUDIT_STEPS):
                    self.assertEqual(browser_result.failures, [])

    def test_server_mount_serves_the_same_shell_for_every_spa_entry(self):
        shell = (WEB / "index.html").read_bytes()
        with TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            (root / "index.html").write_bytes(shell)
            app = FastAPI()
            api.mount_console(app, root)
            self.assertTrue(any(
                route.path == "/{spa_path:path}" and route.methods == {"GET", "HEAD"}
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
              patch.object(session, "_resolve_operator", return_value=operator) as seat,
              patch.object(session, "_session_is_open", return_value=True)):
            retired = client.post(f"{prefix}/login", json={"handle": "fictional", "password": "fictional"})
            self.assertEqual((retired.status_code, retired.json()),
                             (410, {"detail": session._password_retired().detail}))
            start = client.get(f"{prefix}/oidc/start")
            self.assertEqual(start.status_code, 307)
            target = urlsplit(start.headers["location"])
            self.assertEqual(f"{target.scheme}://{target.netloc}", ISSUER)
            query = parse_qs(target.query)
            self.assertEqual(query["redirect_uri"], [f"https://example.edu{prefix}/oidc/callback"])
            self.assertIn(session.OIDC_FLOW_COOKIE, client.cookies)

            missing = client.get(f"{prefix}/oidc/callback", params={"state": query["state"][0]})
            self.assertEqual((missing.status_code, missing.json()),
                             (401, {"detail": session._oidc_refused().detail}))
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
                             (503, {"detail": session._idp_issuer_mismatch().detail}))
            discover.side_effect = OSError("fictional provider unavailable")
            inaccessible = client.get(f"{prefix}/oidc/start")
            self.assertEqual((inaccessible.status_code, inaccessible.json()),
                             (503, {"detail": session._idp_unreachable().detail}))

            configured.return_value = None
            for required_flag, detail in ((False, session._no_idp().detail),
                                          (True, session._oidc_misconfigured().detail)):
                required.return_value = required_flag
                for endpoint in ("start", "callback"):
                    refusal = client.get(f"{prefix}/oidc/{endpoint}")
                    self.assertEqual((refusal.status_code, refusal.json()), (503, {"detail": detail}))

    def test_member_routes_serve_the_html_used_in_the_accessibility_audit(self):
        self.collect()

    @_with_fail_fast_steps
    def test_member_route_accessibility_in_chromium(self):
        with _browser_test_step(self, "collect_member_pages", _MEMBER_AUDIT_STEPS):
            self.collect()
        with _browser_test_step(self, "node_required", _MEMBER_AUDIT_STEPS):
            node = shutil.which("node")
            self.assertIsNotNone(node, "Node is required to run the accessibility audit")
        # 80 real document audits (40 pages at two widths) share a browser. Leave
        # room for them on the two-core hosted fast runner, while bounding both
        # the process and CDP calls.
        deadline = AUDIT_DEADLINE_SECONDS
        timed_out = False
        with _browser_test_step(self, "driver_run", _MEMBER_AUDIT_STEPS):
            try:
                run = _run_member_audit_driver(
                    [node, "src/a11y.chromium.mjs", "--server", "--member-report"],
                    payload=json.dumps(self.pages),
                    env={**os.environ, **COLD_RUNNER_BROWSER_DEADLINES},
                    timeout=deadline,
                )
            except subprocess.TimeoutExpired:
                timed_out = True
        if timed_out:
            with self.subTest(stage="native member audit", deadline_seconds=deadline):
                self.fail("The complete native member audit exceeded its deadline")
            return
        # The native reporter screens rule IDs, runtime failures and cleanup separately.
        # Keep one subtest per finding; neither browser stderr nor DOM selectors belong here.
        with _browser_test_step(self, "report_json_decode", _MEMBER_AUDIT_STEPS):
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
        with _browser_test_step(self, "pages_match", _MEMBER_AUDIT_STEPS):
            self.assertEqual(list(result["pages"]), list(self.responses))
        expected = [(name, width, hashlib.sha256(response.content).hexdigest())
                    for name, response in self.responses.items() for width in (1280, 320)]
        observed = [(row["surface"], row["width"], row["sha256"]) for row in result["observations"]]
        with self.subTest(evidence="served body SHA-256 at each width"):
            self.assertEqual(observed, expected)
        print(result["diagnostics"])


class MemberAuditRegressionChecks(unittest.TestCase):
    @_with_fail_fast_steps
    def test_hidden_body_and_style_only_blank_pages_fail_as_not_rendered(self):
        def run_page(name: str, html_body: str):
            routes = FastAPI()

            @routes.get("/fictional/page", response_class=HTMLResponse)
            def page():
                return html_body

            class SinglePageAudit(ServerAccessibilityPages):
                def collect(self):
                    with TestClient(routes) as client:
                        self.capture(name, client.get("/fictional/page"), 200)

            result = SinglePageAudit("test_member_route_accessibility_in_chromium").run()
            if result.skipped:
                self.skipTest(result.skipped[0][1])
            return result

        visible_html = (
            '<!doctype html><html lang="en"><meta charset="utf-8">'
            "<title>Fictional campus notice</title>"
            "<main><h1>Fictional campus notice</h1><p>This notice is visible.</p></main></html>"
        )
        with _browser_test_step(self, "visible_audit_run", _NOT_RENDERED_CHECK_STEPS):
            visible = run_page("fictional visible notice", visible_html)
        with _browser_test_step(self, "visible_no_errors", _NOT_RENDERED_CHECK_STEPS):
            self.assertEqual(visible.errors, [])
        visible_failure_step = _member_audit_failure_step("visible", visible.failures)
        with _browser_test_step(self, visible_failure_step, _NOT_RENDERED_CHECK_STEPS):
            self.assertEqual(visible.failures, [])

        hidden_narrow_html = (
            '<!doctype html><html lang="en"><meta charset="utf-8">'
            "<style>@media (max-width: 600px) { body { display: none } }</style>"
            "<title>Fictional campus notice</title>"
            "<main><h1>Fictional campus notice</h1><p>Hidden at 320px.</p></main></html>"
        )
        with _browser_test_step(self, "hidden_audit_run", _NOT_RENDERED_CHECK_STEPS):
            hidden = run_page("fictional hidden body", hidden_narrow_html)
        with _browser_test_step(self, "hidden_no_errors", _NOT_RENDERED_CHECK_STEPS):
            self.assertEqual(hidden.errors, [])
        with _browser_test_step(self, "hidden_failed", _NOT_RENDERED_CHECK_STEPS):
            self.assertTrue(hidden.failures, "body { display: none } at 320px must fail as page-not-rendered")
        with _browser_test_step(self, "hidden_not_rendered_message", _NOT_RENDERED_CHECK_STEPS):
            hidden_params = [getattr(test, "params", {}) for test, _ in hidden.failures]
            self.assertIn(
                {"browser_error": "fictional hidden body at 320: The server page did not render at the requested width."},
                hidden_params,
            )

        style_only_html = (
            '<!doctype html><html lang="en"><meta charset="utf-8">'
            "<title>Fictional blank notice</title>"
            "<body><style>body { min-height: 120px; color: #111 }</style></body></html>"
        )
        with _browser_test_step(self, "blank_audit_run", _NOT_RENDERED_CHECK_STEPS):
            blank = run_page("fictional blank body", style_only_html)
        with _browser_test_step(self, "blank_no_errors", _NOT_RENDERED_CHECK_STEPS):
            self.assertEqual(blank.errors, [])
        with _browser_test_step(self, "blank_failed", _NOT_RENDERED_CHECK_STEPS):
            self.assertTrue(blank.failures, "<style>-only blank body must fail as page-not-rendered")
        with _browser_test_step(self, "blank_not_rendered_message", _NOT_RENDERED_CHECK_STEPS):
            blank_params = [getattr(test, "params", {}) for test, _ in blank.failures]
            self.assertIn(
                {"browser_error": "fictional blank body at 1280: The server page did not render at the requested width."},
                blank_params,
            )

    @_with_fail_fast_steps
    def test_outer_timeout_sends_sigterm_so_driver_cleans_up_browser_and_profile(self):
        with _browser_test_step(self, "node_required", _OUTER_TIMEOUT_STEPS):
            node = shutil.which("node")
            self.assertIsNotNone(node, "Node is required to run the accessibility audit")
        with _step_tempdir(self, "libration-outer-timeout-", "sigterm_fixture_setup", _OUTER_TIMEOUT_STEPS) as root:
            with _browser_test_step(self, "sigterm_fixture_setup", _OUTER_TIMEOUT_STEPS):
                browser = root / "hanging-chromium"
                pid_file = root / "browser.pid"
                browser.write_text(
                    "#!/usr/bin/env node\n"
                    "const { createReadStream, writeFileSync } = require('node:fs')\n"
                    "if (process.argv.includes('--version')) { console.log('Chromium 159.0.0.0'); process.exit(0) }\n"
                    "process.on('SIGTERM', () => {})\n"
                    f"writeFileSync({json.dumps(str(pid_file))}, String(process.pid))\n"
                    "createReadStream(null, { fd: 3, encoding: 'utf8' }).resume()\n"
                    "setInterval(() => {}, 1000)\n",
                    encoding="utf-8",
                )
                browser.chmod(0o700)

                routes = FastAPI()

                @routes.get("/fictional/slow", response_class=HTMLResponse)
                def slow():
                    return (
                        '<!doctype html><html lang="en"><title>Fictional slow</title>'
                        "<main><h1>Fictional slow</h1></main></html>"
                    )

                class HangingAudit(ServerAccessibilityPages):
                    def collect(self):
                        with TestClient(routes) as client:
                            self.capture("fictional slow", client.get("/fictional/slow"), 200, "<h1>")

                env = {
                    "TMPDIR": str(root),
                    "LIBRATION_BROWSER_SHELL": str(browser),
                    "LIBRATION_REQUIRE_BROWSER": "1",
                }
            with _browser_test_step(self, "sigterm_audit_run", _OUTER_TIMEOUT_STEPS):
                with (patch.dict(os.environ, env),
                      patch.object(
                          __import__(__name__, fromlist=["AUDIT_DEADLINE_SECONDS"]),
                          "AUDIT_DEADLINE_SECONDS",
                          2,
                      )):
                    result = HangingAudit("test_member_route_accessibility_in_chromium").run()

            with _browser_test_step(self, "sigterm_audit_no_errors", _OUTER_TIMEOUT_STEPS):
                self.assertEqual(result.errors, [])
            with _browser_test_step(self, "sigterm_audit_single_failure", _OUTER_TIMEOUT_STEPS):
                self.assertEqual(len(result.failures), 1)
            with _browser_test_step(self, "sigterm_audit_deadline_message", _OUTER_TIMEOUT_STEPS):
                self.assertIn("exceeded its deadline", result.failures[0][1])
            with _browser_test_step(self, "sigterm_browser_pid_file_exists", _OUTER_TIMEOUT_STEPS):
                self.assertTrue(pid_file.exists(), "hanging browser should have started before outer timeout")
            browser_pid = None
            try:
                with _browser_test_step(self, "sigterm_browser_pid_read", _OUTER_TIMEOUT_STEPS):
                    browser_pid = int(pid_file.read_text(encoding="utf-8"))
                    deadline = time.monotonic() + 2.0
                    while alive(browser_pid) and time.monotonic() < deadline:
                        time.sleep(0.02)
                with _browser_test_step(self, "sigterm_browser_reaped", _OUTER_TIMEOUT_STEPS):
                    self.assertFalse(alive(browser_pid), "SIGTERM cleanup must reap hanging browser process")
            finally:
                if browser_pid is not None:
                    with _browser_test_step(self, "sigterm_browser_fallback_kill", _OUTER_TIMEOUT_STEPS):
                        if alive(browser_pid):
                            os.kill(browser_pid, signal.SIGKILL)
            with _browser_test_step(self, "sigterm_profile_dir_removed", _OUTER_TIMEOUT_STEPS):
                self.assertEqual(list(root.glob("libration-wcag-*")), [], "SIGTERM cleanup must remove profile dir")

            # Also verify escalation to SIGKILL if a driver ignores SIGTERM and leaves a helper in its PGID.
            with _browser_test_step(self, "sigkill_driver_timeout_raised", _OUTER_TIMEOUT_STEPS):
                stubborn_pid_file = root / "stubborn-helper.pid"
                stubborn_script = (
                    "const { spawn } = require('node:child_process');\n"
                    "const { writeFileSync } = require('node:fs');\n"
                    "process.on('SIGTERM', () => {});\n"
                    "const helper = spawn(process.execPath, ['-e', \"process.on('SIGTERM', () => {}); setInterval(() => {}, 1000)\"], { stdio: 'ignore' });\n"
                    f"writeFileSync({json.dumps(str(stubborn_pid_file))}, String(helper.pid));\n"
                    "setInterval(() => {}, 1000);\n"
                )
                with self.assertRaises(subprocess.TimeoutExpired):
                    _run_member_audit_driver(
                        [node, "-e", stubborn_script],
                        payload="",
                        env={**os.environ, "TMPDIR": str(root)},
                        timeout=0.5,
                        grace_seconds=0.3,
                    )
            with _browser_test_step(self, "sigkill_helper_pid_file_exists", _OUTER_TIMEOUT_STEPS):
                self.assertTrue(stubborn_pid_file.exists(), "stubborn helper should have started")
            helper_pid = None
            try:
                with _browser_test_step(self, "sigkill_helper_pid_read", _OUTER_TIMEOUT_STEPS):
                    helper_pid = int(stubborn_pid_file.read_text(encoding="utf-8"))
                    deadline = time.monotonic() + 2.0
                    while alive(helper_pid) and time.monotonic() < deadline:
                        time.sleep(0.02)
                with _browser_test_step(self, "sigkill_helper_reaped", _OUTER_TIMEOUT_STEPS):
                    self.assertFalse(alive(helper_pid), "SIGKILL escalation must reap stubborn process-group helper")
            finally:
                if helper_pid is not None:
                    with _browser_test_step(self, "sigkill_helper_fallback_kill", _OUTER_TIMEOUT_STEPS):
                        if alive(helper_pid):
                            os.kill(helper_pid, signal.SIGKILL)


if __name__ == "__main__":
    unittest.main()
