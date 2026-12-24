"""Derived Ruling-140 shield-seat exclusion totality guard for `/api/console/*`.

Ruling 140 (2026-09-30) and AC-16 / `FICTIONAL_CAMPUS_REGISTRY.md` place the
`shield_officer` and `shield_backup` seats strictly outside the campus
dispatch, triage, approval, freeze, serious-event, escalation, on-call, and
proof-export operational chain.

Modeled on `test_console_route_guard.py` and `test_console_reads_refuse_signed_out.py`:
- **DERIVE, NEVER ENUMERATE.** The subject is EVERY route `app` actually serves
  under `CONSOLE_PREFIXES` (`_resolved()` via `effective_candidates()`), never a
  hand-copied list of operational routes that could go stale when a new route
  lands.
- `SHIELD_SEAT_ALLOWLIST` pins ONLY the small, explicit, ruling-backed set of
  console routes a shield seat MAY reach (session seam, Ruling-206 record
  requests, and Ruling-252/AC-16 shield-aware appeals), each citing its ruling.
- Every other served `/api/console/*` route MUST:
  1. Carry a Ruling-140 shield-seat exclusion dependency in its resolved FastAPI
     dependant tree (semantic check, running BEFORE Pydantic path/body 422
     validation so shield seats never see a 422-vs-403 oracle).
  2. Fail closed over live `TestClient(app)` HTTP requests with HTTP 403
     `{"detail": {"code": "shield_seat", "message": roles.SHIELD_SEAT_MESSAGE}}`
     for BOTH `shield_officer` and `shield_backup`, with zero database
     mutations, zero operational reads, and zero `access.seal` calls — on BOTH
     well-formed and malformed path/body inputs.
  3. Enforce in-handler defense-in-depth when called directly in Python
     (bypassing FastAPI dependency injection).

Zero database connections (`road/suite.py --no-database` safe).
Fictional data only (`example.edu`, synthetic UUIDs).
"""
from __future__ import annotations

from contextlib import contextmanager
import os
import pathlib
import re
import sys
import unittest
from unittest import mock
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi import Depends  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine import roles  # noqa: E402
from packages.spine.api import app as app_mod  # noqa: E402
from packages.spine.api import console_api  # noqa: E402
from packages.spine.api import oncall_roster  # noqa: E402
from packages.spine.api import operator_commands as api_operator_commands  # noqa: E402
from packages.spine.api import record_requests_api  # noqa: E402
from packages.spine.api.app import app  # noqa: E402
from packages.spine.api.session import (  # noqa: E402
    WitnessedOperator,
    require_operator,
)
from packages.spine.tests.test_console_route_guard import (  # noqa: E402
    CONSOLE_PREFIXES,
    _resolved,
    _under_console,
    shadowed_console_routes,
    unclassifiable_console_shapes,
)

TENANT_ID = "00000000-0000-4000-8000-000000000140"
OP_SHIELD_OFFICER_ID = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaa00140"
OP_SHIELD_BACKUP_ID = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaa00141"
OP_OPERATIONAL_ID = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaa00142"
SAMPLE_UUID = "11111111-1111-4111-8111-111111110140"

_PARAM_RE = re.compile(r"\{([^}]+)\}")

EXPECTED_SHIELD_REFUSAL = {
    "detail": {
        "code": "shield_seat",
        "message": roles.SHIELD_SEAT_MESSAGE,
    }
}

#: **THE ONLY CONSOLE ROUTES A SHIELD SEAT MAY REACH, EACH WITH ITS RULING.**
#: Every other `/api/console/*` route served by `app` is operational and MUST
#: refuse `shield_officer` and `shield_backup` with HTTP 403 `shield_seat`.
SHIELD_SEAT_ALLOWLIST: dict[str, str] = {
    # ── Session & authentication seam (Ruling 140, Ruling 213, C3-1c) ────────
    # Shield seats are console seats (`FICTIONAL_CAMPUS_REGISTRY.md`) that must
    # sign in, identify themselves to the shell, and sign out to reach record
    # requests and elevated appeals.
    "POST /api/console/session/login": (
        "Ruling 140 / Ruling 213: sign-in seam minting the session cookie so "
        "shield seats can authenticate to reach record requests and elevated appeals"
    ),
    "POST /api/console/session/logout": (
        "Ruling 140 / Ruling 213: sign-out seam clearing the session cookie "
        "for any console seat including shield_officer and shield_backup"
    ),
    "GET /api/console/session/oidc/start": (
        "Ruling 140 / Ruling 213 / C3-1c: unauthenticated SSO start leg before "
        "any operator session or seat role exists"
    ),
    "GET /api/console/session/oidc/callback": (
        "Ruling 140 / Ruling 213 / C3-1c: unauthenticated SSO callback leg "
        "minting the session cookie for any seated campus operator"
    ),
    "GET /api/console/session/whoami": (
        "Ruling 140 / Ruling 213: returns only the signed-in seat's own "
        "identity metadata so the console shell knows which seat is active"
    ),
    # ── Record requests: shield-seat exclusive domain (Ruling 206, Ruling 140)
    "GET /api/console/record-requests": (
        "Ruling 206 + Ruling 140 (#528): record requests belong exclusively to "
        "shield_officer and shield_backup; record_requests_api._seat refuses "
        "every non-shield seat with 403"
    ),
    "POST /api/console/record-requests/{request_id}/answer": (
        "Ruling 206 + Ruling 140 (#528): shield_officer and shield_backup "
        "answer record requests; record_requests_api._seat enforces shield-only access"
    ),
    "POST /api/console/record-requests/{request_id}/pass": (
        "Ruling 206 + Ruling 140 (#528): shield_officer passes a record request "
        "to shield_backup; record_requests_api._seat enforces officer-only access"
    ),
    "POST /api/console/record-requests/floods/{flood_id}/end": (
        "Ruling 206 + Ruling 140 (#528 / #2513): shield seats close record-request "
        "flood episodes; record_requests_api._seat enforces shield-only access"
    ),
    # ── Appeals: shield-aware elevated-appeal domain (Ruling 252, Ruling 140, AC-16)
    "GET /api/console/appeals": (
        "Ruling 252 + Ruling 140 + AC-16 (#3193 / #3361 / #2697): appeal.open_appeals "
        "is shield-aware, serving elevated appeals to holding shield seats while "
        "marking non-elevated appeals this_seat.code='shield_seat' and card_accessible=False"
    ),
    "POST /api/console/appeals/{appeal_id}/answer": (
        "Ruling 252 + Ruling 140 + AC-16 (#3193 / #3724-#3728): appeal.answer_appeal "
        "admits active holding shield seats on elevated appeals and refuses shield "
        "seats (403 shield_seat) on non-elevated appeals under locked READ COMMITTED checks"
    ),
    "POST /api/console/appeals/{appeal_id}/take-over": (
        "Ruling 252 + Ruling 140 + AC-16 (#3193 / #3724-#3728): appeal.take_over_appeal "
        "admits active shield seats on elevated appeals and refuses shield seats "
        "(403 shield_seat) on non-elevated appeals under locked READ COMMITTED checks"
    ),
    # ── Retention governance, legal holds, and clock pauses (Ruling 140, Ruling B3)
    "GET /api/console/retention": (
        "Ruling 140 + Ruling B3 (#3743): retention overview admits active campus-wide "
        "shield_officer, shield_backup, and approver seats with W6-3 filtering and E10.2 sealing"
    ),
    "POST /api/console/retention/policies/proposals": (
        "Ruling 140 + Ruling B3 (#3743): shield_officer and campus-wide approver seats "
        "may propose institutional retention schedules under two-human dual control"
    ),
    "POST /api/console/retention/policies/proposals/{proposal_id}/co-sign": (
        "Ruling 140 + Ruling B3 (#3743): a second distinct shield_officer or campus-wide "
        "approver seat co-signs and atomically establishes a proposed retention schedule"
    ),
    "POST /api/console/retention/policies/proposals/{proposal_id}/refuse": (
        "Ruling 140 + Ruling B3 (#3743): a second distinct shield_officer or campus-wide "
        "approver seat may record terminal refusal on a pending retention policy proposal"
    ),
    "POST /api/console/retention/policies/proposals/{proposal_id}/revoke": (
        "Ruling 140 + Ruling B3 (#3743): shield_officer and campus-wide approver seats "
        "may withdraw a pending retention policy proposal prior to co-signature"
    ),
    "POST /api/console/retention/legal-holds": (
        "Ruling 140 + Ruling B3 (#3743): shield_officer, shield_backup, and campus-wide "
        "approver seats place legal holds, with person-scoped holds restricted to shield seats"
    ),
    "POST /api/console/retention/legal-holds/{hold_id}/lift": (
        "Ruling 140 + Ruling B3 (#3743): shield_officer, shield_backup, and campus-wide "
        "approver seats lift legal holds under W6-3 and shield-only person-hold guards"
    ),
    "POST /api/console/retention/clocks/{clock_id}/pause": (
        "Ruling 140 + Ruling B3 (#3743): shield_officer, shield_backup, and campus-wide "
        "approver seats manually pause visible report retention clocks with sealed reasons"
    ),
    "POST /api/console/retention/clocks/{clock_id}/resume": (
        "Ruling 140 + Ruling B3 (#3743): shield_officer, shield_backup, and campus-wide "
        "approver seats manually resume human-paused retention clocks while preserving worker holds"
    ),
}


def _shield_guard_dependencies() -> frozenset[object]:
    """Canonical Ruling-140 shield-seat exclusion dependency callables."""
    return frozenset({
        console_api._require_non_shield_operator,
        console_api._require_non_shield_health_operator,
        console_api._require_non_shield_handoff_operator,
        console_api._require_non_shield_triage_command_operator,
        console_api._require_serious_event_approver,
        console_api._require_serious_event_stand_down_approver,
        api_operator_commands._require_non_shield_command_lookup_operator,
        app_mod._require_non_shield_console_operator,
        oncall_roster._require_non_shield_roster_operator,
    })


def _has_shield_exclusion_dep(dependant) -> bool:
    """Semantic check on FastAPI's resolved dependant tree: True iff any
    dependency in `dependant` is one of the canonical Ruling-140 shield-seat
    exclusion dependencies."""
    if dependant is None:
        return False
    guards = _shield_guard_dependencies()
    stack, seen = [dependant], set()
    while stack:
        dep = stack.pop()
        if id(dep) in seen:
            continue
        seen.add(id(dep))
        if dep.call in guards:
            return True
        stack.extend(dep.dependencies)
    return False


def console_shield_status() -> list[tuple[str, bool]]:
    """`("VERB /path", has_shield_exclusion_dep)` for EVERY console route
    the live app serves, derived in walk order."""
    rows, _unknown = _resolved()
    return [
        (key, _has_shield_exclusion_dep(dep))
        for key, dep, _shape in rows
        if _under_console(key.split(" ", 1)[1])
    ]


def _fill_path(path_template: str, *, malformed: bool = False) -> str:
    """Populate path parameters for live HTTP requests."""
    def _replace(match: re.Match[str]) -> str:
        name = match.group(1).split(":", 1)[0]
        if malformed:
            return "not-a-valid-id"
        if name.endswith("_idx"):
            return "0"
        return SAMPLE_UUID

    return _PARAM_RE.sub(_replace, path_template)


def _witnessed(handle: str, operator_id: str) -> WitnessedOperator:
    return WitnessedOperator(
        operator_id=operator_id,
        handle=handle,
        display_name=f"Fictional {handle}",
        tenant_id=TENANT_ID,
        campus="meridian-ridge",
    )


class _StrictShieldCheckCursor:
    """Fail-closed fake cursor that answers ONLY tenancy + Ruling-140
    shield-role queries and raises AssertionError on ANY operational read or
    write."""

    def __init__(self, conn: "_StrictShieldCheckConn") -> None:
        self._conn = conn
        self._row = None

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql: str, params=None):
        compact = " ".join(str(sql).split())
        self._conn.queries.append((compact, params))
        upper = compact.upper()
        if (
            upper.startswith("INSERT ")
            or upper.startswith("UPDATE ")
            or upper.startswith("DELETE ")
        ):
            self._conn.writes.append((compact, params))
            raise AssertionError(
                f"Refused shield seat triggered a DB write: {compact}"
            )
        if compact == "SELECT spine.current_tenant()":
            self._row = (self._conn.tenant_id,)
            return self
        if compact.startswith("SELECT set_config('app.tenant_id'"):
            self._row = (self._conn.tenant_id,)
            return self
        if "FROM spine.operator_roles" in compact and "shield_officer" in compact:
            handle = params["h"] if isinstance(params, dict) else params[-1]
            self._row = (handle in self._conn.shield_handles,)
            return self
        raise AssertionError(
            f"Unexpected operational query executed for refused shield seat: {compact}"
        )

    def fetchone(self):
        return self._row

    def fetchall(self):
        return [self._row] if self._row is not None else []


class _StrictShieldCheckConn:
    """Strict fake connection for zero-DB shield-seat exclusion proofs."""

    def __init__(
        self,
        *,
        shield_handles: frozenset[str] = frozenset({"shield-officer", "shield-backup"}),
        tenant_id: str = TENANT_ID,
    ) -> None:
        self.shield_handles = shield_handles
        self.tenant_id = tenant_id
        self.autocommit = True
        self.closed = False
        self.broken = False
        self.info = type("_Info", (), {"transaction_status": TransactionStatus.IDLE})()
        self.queries: list[tuple[str, object]] = []
        self.writes: list[tuple[str, object]] = []

    def cursor(self):
        return _StrictShieldCheckCursor(self)

    @contextmanager
    def transaction(self):
        yield self


class Ruling140ConsoleShieldExclusionTotalityTest(unittest.TestCase):
    maxDiff = None

    def test_EVERY_operational_console_route_carries_shield_exclusion_dependency(self):
        """THE TOTALITY TOOTH (Ruling 140): every served `/api/console/*` route
        NOT in `SHIELD_SEAT_ALLOWLIST` must reach a Ruling-140 shield-seat
        exclusion dependency in FastAPI's resolved dependant tree — and no
        allowlisted route may carry one."""
        self.assertEqual([], unclassifiable_console_shapes())
        self.assertEqual([], shadowed_console_routes())

        status = console_shield_status()
        self.assertGreater(len(status), 50, "route census collapsed")

        unexcluded = sorted(k for k, guarded in status if not guarded)
        expected_allowed = sorted(SHIELD_SEAT_ALLOWLIST)
        self.assertEqual(
            expected_allowed,
            unexcluded,
            "the set of `/api/console/*` routes without a Ruling-140 "
            "shield-seat exclusion dependency does not match "
            "SHIELD_SEAT_ALLOWLIST. Every operational route MUST carry a "
            "shield-exclusion dependency; only explicit ruling-backed "
            "allowlist routes may omit it.",
        )

    def test_allowlist_tripwire_and_ruling_reasons_are_pinned(self):
        """Second-copy tripwire so no route can be quietly added to
        `SHIELD_SEAT_ALLOWLIST`, no stale allowlist entry can survive, and
        every allowlist entry cites a ruling."""
        expected_exact = [
            "GET /api/console/appeals",
            "GET /api/console/record-requests",
            "GET /api/console/retention",
            "GET /api/console/session/oidc/callback",
            "GET /api/console/session/oidc/start",
            "GET /api/console/session/whoami",
            "POST /api/console/appeals/{appeal_id}/answer",
            "POST /api/console/appeals/{appeal_id}/take-over",
            "POST /api/console/record-requests/floods/{flood_id}/end",
            "POST /api/console/record-requests/{request_id}/answer",
            "POST /api/console/record-requests/{request_id}/pass",
            "POST /api/console/retention/clocks/{clock_id}/pause",
            "POST /api/console/retention/clocks/{clock_id}/resume",
            "POST /api/console/retention/legal-holds",
            "POST /api/console/retention/legal-holds/{hold_id}/lift",
            "POST /api/console/retention/policies/proposals",
            "POST /api/console/retention/policies/proposals/{proposal_id}/co-sign",
            "POST /api/console/retention/policies/proposals/{proposal_id}/refuse",
            "POST /api/console/retention/policies/proposals/{proposal_id}/revoke",
            "POST /api/console/session/login",
            "POST /api/console/session/logout",
        ]
        self.assertEqual(
            expected_exact,
            sorted(SHIELD_SEAT_ALLOWLIST),
            "SHIELD_SEAT_ALLOWLIST moved; any widening requires a founder ruling",
        )
        served = {k for k, _g in console_shield_status()}
        for route, reason in sorted(SHIELD_SEAT_ALLOWLIST.items()):
            with self.subTest(route=route):
                self.assertIn(route, served, "stale allowlist entry")
                self.assertGreater(len(reason.split()), 8, "reason too brief")
                self.assertIn("Ruling ", reason, "allowlist entry must cite a ruling")

    def test_totality_tooth_fires_both_ways_on_test_local_plants(self):
        """Proves the totality tooth cannot pass vacuously: planting an
        unguarded operational route turns it RED naming that route, and a
        planted guarded route is recognized as excluded."""
        prefix = sorted(CONSOLE_PREFIXES)[0]
        unguarded_path = f"{prefix}/planted-r140-unguarded"
        guarded_path = f"{prefix}/planted-r140-guarded"

        def _probe_open(_op=Depends(require_operator)) -> dict:
            return {}

        def _probe_guarded(
            _op=Depends(console_api._require_non_shield_operator),
        ) -> dict:
            return {}

        app.add_api_route(unguarded_path, _probe_open, methods=["POST"])
        app.add_api_route(guarded_path, _probe_guarded, methods=["POST"])
        try:
            unexcluded = {k for k, guarded in console_shield_status() if not guarded}
            allowed = set(SHIELD_SEAT_ALLOWLIST)
            self.assertEqual(
                [f"POST {unguarded_path}"],
                sorted(unexcluded - allowed),
                "a newly planted operational route without shield exclusion was not caught",
            )
            self.assertNotIn(
                f"POST {guarded_path}",
                unexcluded,
                "a planted route carrying _require_non_shield_operator read as unexcluded",
            )
        finally:
            app.router.routes[:] = [
                r for r in app.router.routes
                if getattr(r, "path", None) not in (unguarded_path, guarded_path)
            ]

    def test_live_http_every_operational_route_refuses_both_shield_seats_403_zero_mutation(self):
        """Live `TestClient(app)` sweep over EVERY derived operational route
        (all `/api/console/*` routes outside `SHIELD_SEAT_ALLOWLIST`):
        - Both `shield_officer` and `shield_backup` receive HTTP 403
          `{"detail": {"code": "shield_seat", "message": ...}}`.
        - Zero DB writes, zero operational reads, zero `access.seal` calls.
        - Holds on BOTH valid-shaped path params and malformed path/body inputs
          (pre-validation 403, eliminating any 422-vs-403 oracle)."""
        operational_routes = [
            key for key, _guarded in console_shield_status()
            if key not in SHIELD_SEAT_ALLOWLIST
        ]
        self.assertGreater(len(operational_routes), 45)

        prev_overrides = dict(app.dependency_overrides)
        try:
            for seat_handle, op_id in (
                ("shield-officer", OP_SHIELD_OFFICER_ID),
                ("shield-backup", OP_SHIELD_BACKUP_ID),
            ):
                op = _witnessed(seat_handle, op_id)
                app.dependency_overrides[require_operator] = lambda _op=op: _op
                for route_key in operational_routes:
                    verb, template = route_key.split(" ", 1)
                    has_params = "{" in template
                    variants = [False, True] if has_params else [False]
                    for malformed in variants:
                        path = _fill_path(template, malformed=malformed)
                        with self.subTest(
                            seat=seat_handle,
                            route=route_key,
                            malformed=malformed,
                        ):
                            conn = _StrictShieldCheckConn()

                            @contextmanager
                            def fake_conn():
                                yield conn

                            with (
                                mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}),
                                mock.patch.object(console_api, "_conn", fake_conn),
                                mock.patch.object(console_api, "_shield_conn", fake_conn),
                                mock.patch.object(oncall_roster, "_conn", fake_conn),
                                mock.patch.object(app_mod, "_conn", fake_conn),
                                mock.patch.object(
                                    console_api.access,
                                    "seal",
                                    side_effect=AssertionError("must not seal refused shield seat"),
                                ),
                                mock.patch.object(
                                    app_mod.access,
                                    "seal",
                                    side_effect=AssertionError("must not seal refused shield seat"),
                                ),
                            ):
                                client = TestClient(app, raise_server_exceptions=False)
                                kwargs = {"json": {}} if verb in ("POST", "PUT", "PATCH") else {}
                                resp = client.request(
                                    verb,
                                    path,
                                    follow_redirects=False,
                                    **kwargs,
                                )
                            self.assertEqual(
                                resp.status_code,
                                403,
                                f"{seat_handle} on {verb} {path} ({route_key}): "
                                f"expected 403 shield_seat, got {resp.status_code}: {resp.text}",
                            )
                            self.assertEqual(
                                resp.json(),
                                EXPECTED_SHIELD_REFUSAL,
                                f"{seat_handle} on {route_key} returned non-canonical 403 body",
                            )
                            self.assertEqual(conn.writes, [])
                            self.assertTrue(
                                any(
                                    "FROM spine.operator_roles" in q
                                    for q, _p in conn.queries
                                ),
                                f"shield role check did not run on {route_key}",
                            )
        finally:
            app.dependency_overrides.clear()
            app.dependency_overrides.update(prev_overrides)

    def test_positive_control_allowlisted_routes_admit_shield_seats(self):
        """Proves shield seats are NOT blocked with `403 shield_seat` on
        their allowlisted domains (whoami, record-requests, appeals)."""
        prev_overrides = dict(app.dependency_overrides)
        try:
            for seat_handle, op_id in (
                ("shield-officer", OP_SHIELD_OFFICER_ID),
                ("shield-backup", OP_SHIELD_BACKUP_ID),
            ):
                op = _witnessed(seat_handle, op_id)
                app.dependency_overrides[require_operator] = lambda _op=op: _op
                conn = _StrictShieldCheckConn()

                @contextmanager
                def fake_conn():
                    yield conn

                with (
                    mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}),
                    mock.patch.object(console_api, "_conn", fake_conn),
                    mock.patch.object(console_api, "_shield_conn", fake_conn),
                    mock.patch.object(record_requests_api, "_conn", fake_conn),
                    mock.patch.object(
                        record_requests_api.rr,
                        "shield_role",
                        return_value="shield_officer" if seat_handle == "shield-officer" else "shield_backup",
                    ),
                    mock.patch.object(
                        record_requests_api.rr,
                        "list_requests",
                        return_value={"requests": [], "floods": []},
                    ),
                    mock.patch.object(record_requests_api.access, "seal"),
                    mock.patch.object(console_api, "open_appeals", return_value=[]),
                    mock.patch.object(console_api.access, "seal"),
                ):
                    client = TestClient(app, raise_server_exceptions=False)
                    r_me = client.get("/api/console/session/whoami")
                    r_rr = client.get("/api/console/record-requests")
                    r_ap = client.get("/api/console/appeals")

                self.assertEqual(r_me.status_code, 200, r_me.text)
                self.assertEqual(r_me.json()["handle"], seat_handle)
                self.assertEqual(r_rr.status_code, 200, r_rr.text)
                self.assertEqual(r_ap.status_code, 200, r_ap.text)
        finally:
            app.dependency_overrides.clear()
            app.dependency_overrides.update(prev_overrides)

    def test_non_shield_operational_seat_is_not_refused_as_shield_seat(self):
        """Control: an operational seat (`dean-rivera`) passes shield-seat
        exclusion dependencies without raising 403 `shield_seat`."""
        op = _witnessed("dean-rivera", OP_OPERATIONAL_ID)
        conn = _StrictShieldCheckConn()

        @contextmanager
        def fake_conn():
            yield conn

        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}),
            mock.patch.object(console_api, "_shield_conn", fake_conn),
            mock.patch.object(console_api, "_conn", fake_conn),
        ):
            self.assertEqual(
                console_api._require_non_shield_operator(operator=op).handle,
                "dean-rivera",
            )
            self.assertEqual(
                console_api._require_non_shield_handoff_operator(operator=op).handle,
                "dean-rivera",
            )
            self.assertEqual(
                console_api._require_non_shield_health_operator(operator=op).handle,
                "dean-rivera",
            )
            self.assertEqual(
                console_api._require_non_shield_triage_command_operator(
                    operator=op, command_id=None
                ).handle,
                "dean-rivera",
            )
            self.assertEqual(
                api_operator_commands._require_non_shield_command_lookup_operator(
                    operator=op
                ).handle,
                "dean-rivera",
            )
            self.assertEqual(
                app_mod._require_non_shield_console_operator(operator=op).handle,
                "dean-rivera",
            )
            self.assertEqual(
                oncall_roster._require_non_shield_roster_operator(operator=op).handle,
                "dean-rivera",
            )

    def test_direct_handler_calls_enforce_in_handler_shield_exclusion(self):
        """Defense-in-depth: direct Python calls (bypassing FastAPI DI) to
        newly-guarded operational handlers still refuse both shield seats with
        HTTP 403 `shield_seat` and zero writes."""
        from fastapi import HTTPException

        sample_uuid = uuid.UUID(SAMPLE_UUID)
        sample_cmd_v7 = "01950000-0000-7000-8000-000000000140"
        direct_calls = [
            ("console_escalations", lambda op: console_api.console_escalations(operator=op)),
            (
                "known_outcome",
                lambda op: api_operator_commands.known_outcome(
                    sample_cmd_v7, operator=op
                ),
            ),
            (
                "console_dispose_not_campus_with_command_id",
                lambda op: console_api.console_dispose_not_campus(
                    sample_uuid,
                    console_api.DispositionIn(reason="Fictional check"),
                    operator=op,
                    command_id=[sample_cmd_v7],
                ),
            ),
            (
                "console_card_export",
                lambda op: console_api.console_card_export(sample_uuid, operator=op),
            ),
            (
                "console_resolve_escalation",
                lambda op: console_api.console_resolve_escalation(
                    sample_uuid,
                    console_api.ResolveIn(reason="Fictional check"),
                    operator=op,
                ),
            ),
            (
                "console_approve_notice",
                lambda op: console_api.console_approve_notice(
                    sample_uuid,
                    console_api.ApproveIn(reason="Fictional check"),
                    operator=op,
                ),
            ),
            (
                "console_ratify_card",
                lambda op: console_api.console_ratify_card(
                    sample_uuid,
                    console_api.RatifyIn(
                        issue_class="utility.power",
                        entity_ref="bldg-aspen",
                        urgency="urgent",
                        safety_adjacent=True,
                        reason="Fictional check",
                    ),
                    operator=op,
                ),
            ),
            ("console_queue", lambda op: app_mod.console_queue(operator=op)),
            (
                "console_card_evidence",
                lambda op: app_mod.console_card_evidence(sample_uuid, operator=op),
            ),
            ("get_roster", lambda op: oncall_roster.get_roster(operator=op)),
            (
                "put_roster",
                lambda op: oncall_roster.put_roster(
                    oncall_roster.RosterIn(
                        primary_ref="duty-desk",
                        primary_endpoint="+12015550161",
                    ),
                    operator=op,
                ),
            ),
            ("manual_required", lambda op: oncall_roster.manual_required(operator=op)),
            (
                "record_manual_fallback",
                lambda op: oncall_roster.record_manual_fallback(
                    sample_uuid,
                    oncall_roster.ManualFallbackIn(outcome="attempted"),
                    operator=op,
                ),
            ),
        ]

        for seat_handle, op_id in (
            ("shield-officer", OP_SHIELD_OFFICER_ID),
            ("shield-backup", OP_SHIELD_BACKUP_ID),
        ):
            op = _witnessed(seat_handle, op_id)
            for label, fn in direct_calls:
                with self.subTest(seat=seat_handle, handler=label):
                    conn = _StrictShieldCheckConn()

                    @contextmanager
                    def fake_conn():
                        yield conn

                    with (
                        mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}),
                        mock.patch.object(console_api, "_conn", fake_conn),
                        mock.patch.object(api_operator_commands, "_conn", fake_conn),
                        mock.patch.object(oncall_roster, "_conn", fake_conn),
                        mock.patch.object(app_mod, "_conn", fake_conn),
                    ):
                        with self.assertRaises(HTTPException) as exc_ctx:
                            fn(op)
                    self.assertEqual(exc_ctx.exception.status_code, 403)
                    self.assertEqual(
                        exc_ctx.exception.detail,
                        EXPECTED_SHIELD_REFUSAL["detail"],
                    )
                    self.assertEqual(conn.writes, [])


if __name__ == "__main__":
    unittest.main()
