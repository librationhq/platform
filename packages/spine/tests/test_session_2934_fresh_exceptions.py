"""Zero-DB regression tests for #2934: fresh per-call HTTPException factories in api/session.py.

Defect (#2934):
`packages/spine/api/session.py` previously stored seven module-level singleton
`HTTPException` objects (`_UNWITNESSED`, `_OIDC_REFUSED`, `_NO_IDP`,
`_IDP_UNREACHABLE`, `_IDP_ISSUER_MISMATCH`, `_OIDC_MISCONFIGURED`,
`_PASSWORD_RETIRED`) and re-raised those shared instances across requests, and
raised inside `except` blocks without `from None`.

Re-raising a module-level exception singleton:
1. Pins live `__traceback__` frames (including `f_locals` with Request objects,
   session cookies, OIDC authorization codes, client secrets, passwords, and
   raw IdP subjects) until overwritten by a later failure.
2. Attaches caught exceptions via `__context__` when raised inside `except`
   without `from None`, pinning inner error frames and messages.
3. Races across Starlette/AnyIO worker threads that execute sync FastAPI routes
   concurrently while mutating the same shared exception's `__traceback__` and
   `__context__` slots.

This suite runs with zero PostgreSQL / `db_util` / network dependencies.
"""
from __future__ import annotations

import ast
import concurrent.futures
import gc
import os
import pathlib
import sys
import unittest
import weakref
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi import FastAPI, HTTPException, Request, Response  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from packages.spine.api import oidc, session  # noqa: E402

_REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
_SESSION_PATH = _REPO_ROOT / "packages" / "spine" / "api" / "session.py"

_ISSUER = "https://idp.example.edu"
_CLIENT_ID = "fictional-client-2934"
_CLIENT_SECRET = "fictional-client-secret-2934"
_SESSION_SECRET = "fictional-session-secret-2934"
_TENANT_ID = "00000000-0000-4000-8000-000000002934"
_OPERATOR_ID = "00000000-0000-4000-8000-000000002935"
_FIXED_NOW = 1_780_000_000

_OIDC_ENV_KEYS = (
    "SPINE_OIDC_ISSUER",
    "SPINE_OIDC_CLIENT_ID",
    "SPINE_OIDC_CLIENT_SECRET",
    "SPINE_OIDC_REQUIRED",
    "SPINE_OIDC_REDIRECT_URI",
    "SPINE_SESSION_SECRET",
    "SPINE_TENANT_ID",
)

# Exact character-for-character wire contract for all 7 session refusal factories.
_EXPECTED_FACTORIES: dict[str, tuple[int, str]] = {
    "_unwitnessed": (
        401,
        "this seat has no witnessed session — an operator must sign in. "
        "This refusal does not say whether a session was absent, expired, "
        "or forged, deliberately.",
    ),
    "_oidc_refused": (
        401,
        "sign-in refused — this identity does not hold a seat on this "
        "campus, or the sign-in could not be completed. This refusal does "
        "not say which, deliberately.",
    ),
    "_no_idp": (
        503,
        "no identity provider is configured for this deployment — the "
        "campus sign-in crossing is not wired here. This is a statement "
        "about this deployment, not about you.",
    ),
    "_idp_unreachable": (
        503,
        "the campus identity provider could not be reached — sign-in "
        "cannot start right now. This is a statement about the provider, "
        "not about you; nothing here is wrong with your account.",
    ),
    "_idp_issuer_mismatch": (
        503,
        "the campus identity provider was reached but identifies itself "
        "differently than this deployment expects — sign-in cannot proceed "
        "until the configured issuer matches it. This is a configuration "
        "fault to fix, not a problem with your account.",
    ),
    "_oidc_misconfigured": (
        503,
        "this deployment requires campus single sign-on, but its identity "
        "provider is not fully configured — sign-in is unavailable until an "
        "administrator completes it. No password fallback is offered while "
        "single sign-on is required, deliberately.",
    ),
    "_password_retired": (
        410,
        "the sandbox password retired when this campus crossed to its "
        "identity provider (T1, founder ruling C3-1c, 2026-08-13). Sign in "
        "at /api/console/session/oidc/start — the seat is the same; only "
        "the proof of who you are moved.",
    ),
}


class _Sentinel:
    """Weak-referenceable marker attached to request state to detect frame pinning."""


def _make_request(path: str = "/api/console/session/oidc/start") -> Request:
    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": "GET",
        "scheme": "https",
        "path": path,
        "raw_path": path.encode("ascii"),
        "query_string": b"",
        "headers": [(b"host", b"console.example.edu")],
        "client": ("127.0.0.1", 50000),
        "server": ("console.example.edu", 443),
    }
    return Request(scope)


def _forbid_db(*_args, **_kwargs):
    raise AssertionError("DB must not be contacted in zero-DB test")


def _capture_http_exception(fn) -> HTTPException:
    """Invoke `fn()` and return the raised `HTTPException` with its live
    `__traceback__` intact (`unittest.assertRaises` strips `__traceback__`)."""
    try:
        fn()
    except HTTPException as exc:
        return exc
    raise AssertionError("expected HTTPException to be raised")


class SessionFreshExceptionsTest(unittest.TestCase):
    def setUp(self) -> None:
        self._saved_env = {k: os.environ.get(k) for k in _OIDC_ENV_KEYS}
        for k in _OIDC_ENV_KEYS:
            os.environ.pop(k, None)
        os.environ["SPINE_SESSION_SECRET"] = _SESSION_SECRET
        os.environ["SPINE_TENANT_ID"] = _TENANT_ID
        os.environ["SPINE_OIDC_REDIRECT_URI"] = (
            "https://console.example.edu/api/console/session/oidc/callback"
        )

    def tearDown(self) -> None:
        for k, v in self._saved_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def _configure_oidc(self, *, required: str | None = None) -> None:
        os.environ["SPINE_OIDC_ISSUER"] = _ISSUER
        os.environ["SPINE_OIDC_CLIENT_ID"] = _CLIENT_ID
        os.environ["SPINE_OIDC_CLIENT_SECRET"] = _CLIENT_SECRET
        if required is None:
            os.environ.pop("SPINE_OIDC_REQUIRED", None)
        else:
            os.environ["SPINE_OIDC_REQUIRED"] = required

    # ── 1. Structural & contract invariants ─────────────────────────────
    def test_zero_module_level_exception_instances_in_session_module(self) -> None:
        """`vars(session)` must hold zero `BaseException` (including `HTTPException`) instances."""
        leaked = {
            name: type(val).__name__
            for name, val in vars(session).items()
            if isinstance(val, BaseException)
        }
        self.assertEqual(
            leaked,
            {},
            f"packages/spine/api/session.py must not define module-level exception singletons: {leaked}",
        )

    def test_all_seven_factories_return_fresh_instances_with_exact_wire_contract(self) -> None:
        for name, (expected_status, expected_detail) in _EXPECTED_FACTORIES.items():
            with self.subTest(factory=name):
                factory = getattr(session, name, None)
                self.assertTrue(
                    callable(factory),
                    f"session.{name} must be a callable factory",
                )
                exc1 = factory()
                exc2 = factory()
                self.assertIsInstance(exc1, HTTPException)
                self.assertIsInstance(exc2, HTTPException)
                self.assertIsNot(exc1, exc2)
                self.assertEqual(exc1.status_code, expected_status)
                self.assertEqual(exc2.status_code, expected_status)
                self.assertEqual(exc1.detail, expected_detail)
                self.assertEqual(exc2.detail, expected_detail)
                self.assertIsNone(exc1.headers)
                self.assertIsNone(exc2.headers)

    def test_every_raise_inside_except_handler_uses_from_none(self) -> None:
        """AST guard: every `raise <expr>` directly inside an `except` block in
        `packages/spine/api/session.py` must detach `__context__` via `from None`."""
        tree = ast.parse(_SESSION_PATH.read_text(encoding="utf-8"), filename=str(_SESSION_PATH))
        violations: list[int] = []
        for node in ast.walk(tree):
            if isinstance(node, ast.ExceptHandler):
                for child in ast.walk(node):
                    if isinstance(child, ast.Raise) and child.exc is not None:
                        is_from_none = (
                            isinstance(child.cause, ast.Constant)
                            and child.cause.value is None
                        )
                        if not is_from_none:
                            violations.append(child.lineno)
        self.assertEqual(
            violations,
            [],
            f"raise inside except without `from None` at lines {violations}",
        )

    # ── 2. require_operator fresh instances + no frame pinning ──────────
    def test_require_operator_raises_fresh_http_exception_across_all_failure_paths(self) -> None:
        valid_token = session.mint_token(_OPERATOR_ID, _TENANT_ID, now=_FIXED_NOW)
        wrong_tenant = session.mint_token(
            _OPERATOR_ID, "00000000-0000-4000-8000-000000009999", now=_FIXED_NOW
        )
        fake_op = session.WitnessedOperator(
            operator_id=_OPERATOR_ID,
            handle="fictional-op",
            display_name="Fictional Operator",
            tenant_id=_TENANT_ID,
            campus="Meridian Campus",
        )

        with (
            mock.patch.object(session.time, "time", return_value=_FIXED_NOW),
            mock.patch.object(session, "_conn", side_effect=_forbid_db),
        ):
            cases = [
                ("missing_cookie", lambda: session.require_operator(session=None)),
                ("bad_signature", lambda: session.require_operator(session="a.b")),
                (
                    "missing_sid",
                    lambda: session.require_operator(
                        session=self._token_without_sid()
                    ),
                ),
                ("wrong_tenant", lambda: session.require_operator(session=wrong_tenant)),
            ]

            for label, fn in cases:
                with self.subTest(case=label):
                    exc1 = _capture_http_exception(fn)
                    exc2 = _capture_http_exception(fn)
                    self.assertIsNot(exc1, exc2)
                    self.assertIsNotNone(exc1.__traceback__)
                    self.assertIsNotNone(exc2.__traceback__)
                    self.assertIsNot(exc1.__traceback__, exc2.__traceback__)
                    self.assertEqual(exc1.status_code, 401)
                    self.assertEqual(
                        exc1.detail, _EXPECTED_FACTORIES["_unwitnessed"][1]
                    )
                    self.assertIsNone(exc1.__context__)
                    self.assertIsNone(exc1.__cause__)

            # Operator disabled / missing in directory -> fresh 401.
            with mock.patch.object(session, "_resolve_operator", return_value=None):
                with self.assertRaises(HTTPException) as ctx1:
                    session.require_operator(session=valid_token)
                with self.assertRaises(HTTPException) as ctx2:
                    session.require_operator(session=valid_token)
                self.assertIsNot(ctx1.exception, ctx2.exception)
                self.assertEqual(ctx1.exception.status_code, 401)
                self.assertEqual(
                    ctx1.exception.detail, _EXPECTED_FACTORIES["_unwitnessed"][1]
                )

            # Session ended via logout -> fresh 401.
            with (
                mock.patch.object(session, "_resolve_operator", return_value=fake_op),
                mock.patch.object(session, "_session_is_open", return_value=False),
            ):
                with self.assertRaises(HTTPException) as ctx1:
                    session.require_operator(session=valid_token)
                with self.assertRaises(HTTPException) as ctx2:
                    session.require_operator(session=valid_token)
                self.assertIsNot(ctx1.exception, ctx2.exception)
                self.assertEqual(ctx1.exception.status_code, 401)
                self.assertEqual(
                    ctx1.exception.detail, _EXPECTED_FACTORIES["_unwitnessed"][1]
                )

    @staticmethod
    def _token_without_sid() -> str:
        import json

        payload = {
            "op": _OPERATOR_ID,
            "tid": _TENANT_ID,
            "exp": _FIXED_NOW + 300,
        }
        msg = session._b64e(
            json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
        )
        return f"{msg}.{session._sign(msg)}"

    # ── 3. login posture gates ──────────────────────────────────────────
    def test_login_posture_gates_raise_fresh_instances_and_do_not_pin_request_frames(self) -> None:
        body = session.LoginIn(handle="operator-fictional", password="fictional-password-2934")

        with mock.patch.object(session, "_conn", side_effect=_forbid_db):
            # Configured IdP -> 410 _password_retired()
            self._configure_oidc()
            with self.assertRaises(HTTPException) as c1:
                session.login(body, _make_request("/api/console/session/login"), Response())
            with self.assertRaises(HTTPException) as c2:
                session.login(body, _make_request("/api/console/session/login"), Response())
            self.assertIsNot(c1.exception, c2.exception)
            self.assertEqual(c1.exception.status_code, 410)
            self.assertEqual(
                c1.exception.detail, _EXPECTED_FACTORIES["_password_retired"][1]
            )
            self.assertIsNone(c1.exception.__context__)
            self.assertIsNone(c1.exception.__cause__)

            # Required + partial IdP -> 503 _oidc_misconfigured()
            os.environ.pop("SPINE_OIDC_CLIENT_SECRET", None)
            os.environ["SPINE_OIDC_REQUIRED"] = "1"
            with self.assertRaises(HTTPException) as m1:
                session.login(body, _make_request("/api/console/session/login"), Response())
            with self.assertRaises(HTTPException) as m2:
                session.login(body, _make_request("/api/console/session/login"), Response())
            self.assertIsNot(m1.exception, m2.exception)
            self.assertEqual(m1.exception.status_code, 503)
            self.assertEqual(
                m1.exception.detail, _EXPECTED_FACTORIES["_oidc_misconfigured"][1]
            )
            self.assertIsNone(m1.exception.__context__)
            self.assertIsNone(m1.exception.__cause__)

        # Weakref liveness check: request state must be garbage-collected after refusal.
        def _trigger_retired() -> weakref.ref:
            req = _make_request("/api/console/session/login")
            marker = _Sentinel()
            req.state.marker = marker
            ref = weakref.ref(marker)
            try:
                session.login(body, req, Response())
            except HTTPException:
                pass
            return ref

        self._configure_oidc()
        with mock.patch.object(session, "_conn", side_effect=_forbid_db):
            ref = _trigger_retired()
        gc.collect()
        self.assertIsNone(ref(), "login refusal pinned Request locals via module-level exception")

    # ── 4. oidc_start failure paths + from None ─────────────────────────
    def test_oidc_start_failure_paths_raise_fresh_instances_with_detached_context(self) -> None:
        with mock.patch.object(session, "_conn", side_effect=_forbid_db):
            # Unconfigured, not required -> 503 _no_idp()
            with self.assertRaises(HTTPException) as n1:
                session.oidc_start(_make_request())
            with self.assertRaises(HTTPException) as n2:
                session.oidc_start(_make_request())
            self.assertIsNot(n1.exception, n2.exception)
            self.assertEqual(n1.exception.status_code, 503)
            self.assertEqual(n1.exception.detail, _EXPECTED_FACTORIES["_no_idp"][1])
            self.assertIsNone(n1.exception.__context__)
            self.assertIsNone(n1.exception.__cause__)

            # Required + unconfigured -> 503 _oidc_misconfigured()
            os.environ["SPINE_OIDC_REQUIRED"] = "1"
            with self.assertRaises(HTTPException) as m1:
                session.oidc_start(_make_request())
            with self.assertRaises(HTTPException) as m2:
                session.oidc_start(_make_request())
            self.assertIsNot(m1.exception, m2.exception)
            self.assertEqual(m1.exception.status_code, 503)
            self.assertEqual(
                m1.exception.detail, _EXPECTED_FACTORIES["_oidc_misconfigured"][1]
            )

            # Configured + IssuerMismatch (:858) -> 503 _idp_issuer_mismatch() from None
            self._configure_oidc()
            with (
                mock.patch.object(
                    oidc,
                    "discover",
                    side_effect=oidc.IssuerMismatch("fictional-mismatched-issuer"),
                ),
                self.assertLogs(session._LOG, level="WARNING"),
            ):
                with self.assertRaises(HTTPException) as im1:
                    session.oidc_start(_make_request())
                with self.assertRaises(HTTPException) as im2:
                    session.oidc_start(_make_request())
            self.assertIsNot(im1.exception, im2.exception)
            self.assertEqual(im1.exception.status_code, 503)
            self.assertEqual(
                im1.exception.detail, _EXPECTED_FACTORIES["_idp_issuer_mismatch"][1]
            )
            self.assertIsNone(im1.exception.__context__)
            self.assertIsNone(im1.exception.__cause__)
            self.assertTrue(im1.exception.__suppress_context__)

            # Configured + discovery error (:864) -> 503 _idp_unreachable() from None
            with (
                mock.patch.object(
                    oidc,
                    "discover",
                    side_effect=OSError("fictional-discovery-failure"),
                ),
                self.assertLogs(session._LOG, level="ERROR"),
            ):
                with self.assertRaises(HTTPException) as u1:
                    session.oidc_start(_make_request())
                with self.assertRaises(HTTPException) as u2:
                    session.oidc_start(_make_request())
            self.assertIsNot(u1.exception, u2.exception)
            self.assertEqual(u1.exception.status_code, 503)
            self.assertEqual(
                u1.exception.detail, _EXPECTED_FACTORIES["_idp_unreachable"][1]
            )
            self.assertIsNone(u1.exception.__context__)
            self.assertIsNone(u1.exception.__cause__)
            self.assertTrue(u1.exception.__suppress_context__)

        # Weakref liveness check on except-block raise: neither the Request nor
        # the inner caught exception is retained (even while the raised
        # HTTPException itself is still alive).
        def _trigger_unreachable_with_inner_ref() -> tuple[HTTPException, weakref.ref]:
            holder: list[weakref.ref] = []

            def _boom(_issuer: str):
                err = OSError("fictional-outage")
                marker = _Sentinel()
                err.marker = marker  # type: ignore[attr-defined]
                holder.append(weakref.ref(marker))
                raise err

            with (
                mock.patch.object(oidc, "discover", side_effect=_boom),
                self.assertLogs(session._LOG, level="ERROR"),
            ):
                raised = _capture_http_exception(
                    lambda: session.oidc_start(_make_request())
                )
            return raised, holder[0]

        live_exc, inner_ref = _trigger_unreachable_with_inner_ref()
        gc.collect()
        self.assertIsNone(live_exc.__context__)
        self.assertIsNone(
            inner_ref(),
            "oidc_start HTTPException retained the caught inner exception via __context__",
        )
        del live_exc

        def _trigger_unreachable() -> weakref.ref:
            req = _make_request()
            marker = _Sentinel()
            req.state.marker = marker
            ref = weakref.ref(marker)
            with (
                mock.patch.object(oidc, "discover", side_effect=OSError("fictional-outage")),
                self.assertLogs(session._LOG, level="ERROR"),
            ):
                try:
                    session.oidc_start(req)
                except HTTPException:
                    pass
            return ref

        ref = _trigger_unreachable()
        gc.collect()
        self.assertIsNone(
            ref(), "oidc_start refusal pinned Request locals via module-level exception"
        )

    # ── 5. oidc_callback failure paths + from None (:923 & :935) ────────
    def test_oidc_callback_failure_paths_raise_fresh_instances_with_detached_context(self) -> None:
        cb_path = "/api/console/session/oidc/callback"
        with (
            mock.patch.object(session.time, "time", return_value=_FIXED_NOW),
            mock.patch.object(session, "_conn", side_effect=_forbid_db),
        ):
            # Unconfigured -> 503 _no_idp()
            with self.assertRaises(HTTPException) as n1:
                session.oidc_callback(_make_request(cb_path), code="c", state="s", flow=None)
            with self.assertRaises(HTTPException) as n2:
                session.oidc_callback(_make_request(cb_path), code="c", state="s", flow=None)
            self.assertIsNot(n1.exception, n2.exception)
            self.assertEqual(n1.exception.status_code, 503)
            self.assertEqual(n1.exception.detail, _EXPECTED_FACTORIES["_no_idp"][1])

            # Required + unconfigured -> 503 _oidc_misconfigured()
            os.environ["SPINE_OIDC_REQUIRED"] = "1"
            with self.assertRaises(HTTPException) as m1:
                session.oidc_callback(_make_request(cb_path), code="c", state="s", flow=None)
            with self.assertRaises(HTTPException) as m2:
                session.oidc_callback(_make_request(cb_path), code="c", state="s", flow=None)
            self.assertIsNot(m1.exception, m2.exception)
            self.assertEqual(m1.exception.status_code, 503)
            self.assertEqual(
                m1.exception.detail, _EXPECTED_FACTORIES["_oidc_misconfigured"][1]
            )

            # Configured IdP
            self._configure_oidc()
            valid_flow = session._mint_flow("fictional-state", "fictional-nonce", now=_FIXED_NOW)

            # Missing/mismatched flow cookie
            with self.assertLogs(session._LOG, level="WARNING"):
                with self.assertRaises(HTTPException) as f1:
                    session.oidc_callback(
                        _make_request(cb_path), code="c", state="wrong", flow=valid_flow
                    )
                with self.assertRaises(HTTPException) as f2:
                    session.oidc_callback(
                        _make_request(cb_path), code="c", state="wrong", flow=valid_flow
                    )
            self.assertIsNot(f1.exception, f2.exception)
            self.assertEqual(f1.exception.status_code, 401)
            self.assertEqual(f1.exception.detail, _EXPECTED_FACTORIES["_oidc_refused"][1])

            # Missing code
            with self.assertLogs(session._LOG, level="WARNING"):
                with self.assertRaises(HTTPException) as mc1:
                    session.oidc_callback(
                        _make_request(cb_path),
                        code=None,
                        state="fictional-state",
                        flow=valid_flow,
                    )
                with self.assertRaises(HTTPException) as mc2:
                    session.oidc_callback(
                        _make_request(cb_path),
                        code=None,
                        state="fictional-state",
                        flow=valid_flow,
                    )
            self.assertIsNot(mc1.exception, mc2.exception)
            self.assertEqual(mc1.exception.status_code, 401)
            self.assertEqual(mc1.exception.detail, _EXPECTED_FACTORIES["_oidc_refused"][1])

            # Code exchange exception (:923) -> 401 _oidc_refused() from None
            with (
                mock.patch.object(
                    oidc, "discover", side_effect=RuntimeError("fictional-exchange-secret")
                ),
                self.assertLogs(session._LOG, level="ERROR"),
            ):
                with self.assertRaises(HTTPException) as ex1:
                    session.oidc_callback(
                        _make_request(cb_path),
                        code="fictional-code",
                        state="fictional-state",
                        flow=valid_flow,
                    )
                with self.assertRaises(HTTPException) as ex2:
                    session.oidc_callback(
                        _make_request(cb_path),
                        code="fictional-code",
                        state="fictional-state",
                        flow=valid_flow,
                    )
            self.assertIsNot(ex1.exception, ex2.exception)
            self.assertEqual(ex1.exception.status_code, 401)
            self.assertEqual(ex1.exception.detail, _EXPECTED_FACTORIES["_oidc_refused"][1])
            self.assertIsNone(ex1.exception.__context__)
            self.assertIsNone(ex1.exception.__cause__)
            self.assertTrue(ex1.exception.__suppress_context__)

            # Unstorable subject ValueError (:935) -> 401 _oidc_refused() from None
            with (
                mock.patch.object(oidc, "discover", return_value={"issuer": _ISSUER}),
                mock.patch.object(oidc, "exchange_code", return_value="fictional-raw-jwt"),
                mock.patch.object(oidc, "fetch_jwks", return_value=[]),
                mock.patch.object(
                    oidc, "validate_id_token", return_value="fictional-sub\ud800"
                ),
                self.assertLogs(session._LOG, level="WARNING"),
            ):
                with self.assertRaises(HTTPException) as su1:
                    session.oidc_callback(
                        _make_request(cb_path),
                        code="fictional-code",
                        state="fictional-state",
                        flow=valid_flow,
                    )
                with self.assertRaises(HTTPException) as su2:
                    session.oidc_callback(
                        _make_request(cb_path),
                        code="fictional-code",
                        state="fictional-state",
                        flow=valid_flow,
                    )
            self.assertIsNot(su1.exception, su2.exception)
            self.assertEqual(su1.exception.status_code, 401)
            self.assertEqual(su1.exception.detail, _EXPECTED_FACTORIES["_oidc_refused"][1])
            self.assertIsNone(su1.exception.__context__)
            self.assertIsNone(su1.exception.__cause__)
            self.assertTrue(su1.exception.__suppress_context__)

            # Invalid ID token (None) -> fresh 401 _oidc_refused()
            with (
                mock.patch.object(oidc, "discover", return_value={"issuer": _ISSUER}),
                mock.patch.object(oidc, "exchange_code", return_value="fictional-raw-jwt"),
                mock.patch.object(oidc, "fetch_jwks", return_value=[]),
                mock.patch.object(oidc, "validate_id_token", return_value=None),
                self.assertLogs(session._LOG, level="WARNING"),
            ):
                with self.assertRaises(HTTPException) as vt1:
                    session.oidc_callback(
                        _make_request(cb_path),
                        code="fictional-code",
                        state="fictional-state",
                        flow=valid_flow,
                    )
                with self.assertRaises(HTTPException) as vt2:
                    session.oidc_callback(
                        _make_request(cb_path),
                        code="fictional-code",
                        state="fictional-state",
                        flow=valid_flow,
                    )
            self.assertIsNot(vt1.exception, vt2.exception)
            self.assertEqual(vt1.exception.status_code, 401)
            self.assertEqual(vt1.exception.detail, _EXPECTED_FACTORIES["_oidc_refused"][1])

            # Unknown subject (_resolve_by_subject -> None) -> fresh 401 _oidc_refused()
            with (
                mock.patch.object(oidc, "discover", return_value={"issuer": _ISSUER}),
                mock.patch.object(oidc, "exchange_code", return_value="fictional-raw-jwt"),
                mock.patch.object(oidc, "fetch_jwks", return_value=[]),
                mock.patch.object(
                    oidc, "validate_id_token", return_value="fictional-unseated-sub"
                ),
                mock.patch.object(session, "_resolve_by_subject", return_value=None),
                self.assertLogs(session._LOG, level="WARNING"),
            ):
                with self.assertRaises(HTTPException) as ns1:
                    session.oidc_callback(
                        _make_request(cb_path),
                        code="fictional-code",
                        state="fictional-state",
                        flow=valid_flow,
                    )
                with self.assertRaises(HTTPException) as ns2:
                    session.oidc_callback(
                        _make_request(cb_path),
                        code="fictional-code",
                        state="fictional-state",
                        flow=valid_flow,
                    )
            self.assertIsNot(ns1.exception, ns2.exception)
            self.assertEqual(ns1.exception.status_code, 401)
            self.assertEqual(ns1.exception.detail, _EXPECTED_FACTORIES["_oidc_refused"][1])

        # Weakref liveness check on callback exchange failure (:923)
        def _trigger_cb_exchange_fail() -> weakref.ref:
            req = _make_request(cb_path)
            marker = _Sentinel()
            req.state.marker = marker
            ref = weakref.ref(marker)
            with (
                mock.patch.object(session.time, "time", return_value=_FIXED_NOW),
                mock.patch.object(
                    oidc, "discover", side_effect=RuntimeError("fictional-secret-boom")
                ),
                self.assertLogs(session._LOG, level="ERROR"),
            ):
                try:
                    session.oidc_callback(
                        req,
                        code="fictional-code",
                        state="fictional-state",
                        flow=valid_flow,
                    )
                except HTTPException:
                    pass
            return ref

        ref = _trigger_cb_exchange_fail()
        gc.collect()
        self.assertIsNone(
            ref(), "oidc_callback refusal pinned Request locals via module-level exception"
        )

    # ── 6. Concurrent worker-thread non-sharing ─────────────────────────
    def test_concurrent_refusals_across_threads_produce_distinct_instances(self) -> None:
        self._configure_oidc()
        valid_flow = session._mint_flow("fictional-state", "fictional-nonce", now=_FIXED_NOW)
        body = session.LoginIn(handle="operator-fictional", password="fictional-password-2934")

        def _capture_obj(i: int) -> HTTPException:
            try:
                mode = i % 4
                if mode == 0:
                    session.require_operator(session=None)
                elif mode == 1:
                    session.login(body, _make_request("/api/console/session/login"), Response())
                elif mode == 2:
                    session.oidc_start(_make_request("/api/console/session/oidc/start"))
                else:
                    session.oidc_callback(
                        _make_request("/api/console/session/oidc/callback"),
                        code="fictional-code",
                        state="fictional-state",
                        flow=valid_flow,
                    )
            except HTTPException as exc:
                return exc
            raise AssertionError("expected HTTPException")

        with (
            mock.patch.object(session.time, "time", return_value=_FIXED_NOW),
            mock.patch.object(session, "_conn", side_effect=_forbid_db),
            mock.patch.object(
                oidc, "discover", side_effect=OSError("fictional-concurrent-outage")
            ),
            self.assertLogs(session._LOG, level="ERROR"),
        ):
            with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
                excs = list(pool.map(_capture_obj, range(32)))

        self.assertEqual(len(excs), 32)
        self.assertEqual(len({id(e) for e in excs}), len(excs))
        for exc in excs:
            self.assertIsNone(exc.__context__)
            self.assertIsNone(exc.__cause__)

    # ── 7. Public HTTP entry via FastAPI TestClient ─────────────────────
    def test_public_http_routes_preserve_exact_wire_responses(self) -> None:
        mini_app = FastAPI()
        mini_app.include_router(session.router)
        client = TestClient(mini_app, raise_server_exceptions=False)
        self.addCleanup(client.close)

        with mock.patch.object(session, "_conn", side_effect=_forbid_db):
            # whoami without session -> 401
            r = client.get("/api/console/session/whoami")
            self.assertEqual(r.status_code, 401)
            self.assertEqual(r.json(), {"detail": _EXPECTED_FACTORIES["_unwitnessed"][1]})

            # oidc/start unconfigured -> 503
            r = client.get("/api/console/session/oidc/start", follow_redirects=False)
            self.assertEqual(r.status_code, 503)
            self.assertEqual(r.json(), {"detail": _EXPECTED_FACTORIES["_no_idp"][1]})

            # login with required latch + no IdP -> 503
            os.environ["SPINE_OIDC_REQUIRED"] = "1"
            r = client.post(
                "/api/console/session/login",
                json={"handle": "operator-fictional", "password": "fictional-password-2934"},
            )
            self.assertEqual(r.status_code, 503)
            self.assertEqual(
                r.json(), {"detail": _EXPECTED_FACTORIES["_oidc_misconfigured"][1]}
            )

            # login with configured IdP -> 410
            self._configure_oidc()
            r = client.post(
                "/api/console/session/login",
                json={"handle": "operator-fictional", "password": "fictional-password-2934"},
            )
            self.assertEqual(r.status_code, 410)
            self.assertEqual(
                r.json(), {"detail": _EXPECTED_FACTORIES["_password_retired"][1]}
            )

            # oidc/start issuer mismatch -> 503
            with (
                mock.patch.object(
                    oidc, "discover", side_effect=oidc.IssuerMismatch("fictional-mismatch")
                ),
                self.assertLogs(session._LOG, level="WARNING"),
            ):
                r = client.get("/api/console/session/oidc/start", follow_redirects=False)
            self.assertEqual(r.status_code, 503)
            self.assertEqual(
                r.json(), {"detail": _EXPECTED_FACTORIES["_idp_issuer_mismatch"][1]}
            )

            # oidc/start unreachable -> 503
            with (
                mock.patch.object(
                    oidc, "discover", side_effect=OSError("fictional-unreachable")
                ),
                self.assertLogs(session._LOG, level="ERROR"),
            ):
                r = client.get("/api/console/session/oidc/start", follow_redirects=False)
            self.assertEqual(r.status_code, 503)
            self.assertEqual(
                r.json(), {"detail": _EXPECTED_FACTORIES["_idp_unreachable"][1]}
            )

            # oidc/callback refused -> 401
            with self.assertLogs(session._LOG, level="WARNING"):
                r = client.get(
                    "/api/console/session/oidc/callback?code=c&state=s",
                    follow_redirects=False,
                )
            self.assertEqual(r.status_code, 401)
            self.assertEqual(r.json(), {"detail": _EXPECTED_FACTORIES["_oidc_refused"][1]})


if __name__ == "__main__":
    unittest.main()
