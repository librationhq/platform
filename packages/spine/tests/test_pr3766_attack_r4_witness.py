"""Adversarial attack witness for PR #3766 Round 4 (head 2a2d8403293921f442f999d6aac39df35f886945).

Four live, deterministic blocking witnesses runnable against unmodified PR #3766
on both Python 3.14 and Python 3.12 with `-B -W error::DeprecationWarning -W error::ResourceWarning`.
Uses real `psycopg`, `pydantic`, and `fastapi` whenever installed, and falls back
to minimal in-memory stubs only for missing third-party packages in stdlib-only
sandbox environments so the exact production functions execute live in both.
"""
from __future__ import annotations

import ast
from contextlib import contextmanager
from datetime import datetime, timezone
import enum
import importlib.util
import os
import pathlib
import sys
import types
import unittest
from unittest import mock
import uuid

_THIS = pathlib.Path(__file__).resolve()
_DEFAULT_ROOT = (
    _THIS.parents[3]
    if _THIS.parent.name == "tests"
    else _THIS.parents[1] / "clone"
)
REPO_ROOT = pathlib.Path(
    os.environ.get("PR3766_REPO_ROOT", str(_DEFAULT_ROOT))
).resolve()
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


def _ensure_optional_shims() -> None:
    """Install minimal shims ONLY for third-party packages absent in stdlib-only venvs."""
    if importlib.util.find_spec("psycopg") is None and "psycopg" not in sys.modules:
        pg = types.ModuleType("psycopg")
        pg_errors = types.ModuleType("psycopg.errors")
        for err_name in (
            "Error",
            "DatabaseError",
            "DataError",
            "IntegrityError",
            "InterfaceError",
            "InternalError",
            "NotSupportedError",
            "OperationalError",
            "ProgrammingError",
            "UniqueViolation",
            "CheckViolation",
            "ForeignKeyViolation",
            "NotNullViolation",
            "InsufficientPrivilege",
            "RaiseException",
            "DivisionByZero",
            "SerializationFailure",
            "DeadlockDetected",
            "LockNotAvailable",
        ):
            setattr(pg_errors, err_name, type(err_name, (Exception,), {}))
        pg.errors = pg_errors
        for top_err in (
            "Error",
            "DatabaseError",
            "DataError",
            "IntegrityError",
            "InterfaceError",
            "InternalError",
            "NotSupportedError",
            "OperationalError",
            "ProgrammingError",
        ):
            setattr(pg, top_err, getattr(pg_errors, top_err))
        pg.Cursor = type("Cursor", (), {})
        pg.Connection = type("Connection", (), {})

        class _IsoLevel(enum.IntEnum):
            READ_UNCOMMITTED = 1
            READ_COMMITTED = 2
            REPEATABLE_READ = 3
            SERIALIZABLE = 4

        pg.IsolationLevel = _IsoLevel

        class _TxStatus(enum.IntEnum):
            IDLE = 0
            ACTIVE = 1
            INTRANS = 2
            INERROR = 3
            UNKNOWN = 4

        pg_pq = types.ModuleType("psycopg.pq")
        pg_pq.TransactionStatus = _TxStatus
        pg.pq = pg_pq
        pg_sql = types.ModuleType("psycopg.sql")
        pg_sql.SQL = lambda s: s
        pg_sql.Identifier = lambda s: s
        pg_sql.Composed = lambda parts: "".join(str(p) for p in parts)
        pg.sql = pg_sql
        pg_rows = types.ModuleType("psycopg.rows")
        pg_rows.dict_row = object()
        pg_types = types.ModuleType("psycopg.types")
        pg_types_json = types.ModuleType("psycopg.types.json")
        pg_types_json.Json = lambda obj: obj
        pg_types_json.Jsonb = lambda obj: obj
        pg.connect = lambda *a, **kw: (_ for _ in ()).throw(
            RuntimeError("no live DB in stdlib-only sandbox")
        )
        sys.modules["psycopg"] = pg
        sys.modules["psycopg.errors"] = pg_errors
        sys.modules["psycopg.pq"] = pg_pq
        sys.modules["psycopg.sql"] = pg_sql
        sys.modules["psycopg.rows"] = pg_rows
        sys.modules["psycopg.types"] = pg_types
        sys.modules["psycopg.types.json"] = pg_types_json

    if importlib.util.find_spec("pydantic") is None and "pydantic" not in sys.modules:
        pyd = types.ModuleType("pydantic")

        class _FieldInfo:
            def __init__(self, default=..., **kw):
                self.default = default
                self.kw = kw

        class _BaseModel:
            model_config = {}

            def __init__(self, **kwargs):
                self.model_fields_set = set(kwargs.keys())
                for cls in reversed(type(self).__mro__):
                    for k, v in vars(cls).items():
                        if k.startswith("_") or k in ("model_config", "model_fields_set"):
                            continue
                        if isinstance(v, _FieldInfo):
                            if k not in kwargs and v.default is not ...:
                                kwargs[k] = v.default
                        elif not callable(v) and not isinstance(
                            v, (classmethod, staticmethod, property)
                        ):
                            if k not in kwargs:
                                kwargs[k] = v
                for k, v in kwargs.items():
                    setattr(self, k, v)

            def model_dump(self, mode=None):
                out = {}
                for k, v in vars(self).items():
                    if k == "model_fields_set":
                        continue
                    if isinstance(v, datetime):
                        out[k] = v.isoformat()
                    elif isinstance(v, uuid.UUID):
                        out[k] = str(v)
                    else:
                        out[k] = v
                return out

        pyd.BaseModel = _BaseModel
        pyd.ConfigDict = lambda **kw: dict(kw)
        pyd.Field = lambda default=..., **kw: _FieldInfo(default=default, **kw)
        pyd.PrivateAttr = lambda default=..., **kw: _FieldInfo(default=default, **kw)
        pyd.AwareDatetime = datetime
        pyd.ValidationError = type("ValidationError", (ValueError,), {})
        pyd.field_validator = lambda *a, **kw: (lambda f: f)
        pyd.model_validator = lambda *a, **kw: (lambda f: f)
        pyd.model_serializer = lambda *a, **kw: (lambda f: f)
        sys.modules["pydantic"] = pyd

    if importlib.util.find_spec("fastapi") is None and "fastapi" not in sys.modules:
        fa = types.ModuleType("fastapi")

        class _HTTPException(Exception):
            def __init__(self, status_code: int, detail=None, headers=None):
                self.status_code = status_code
                self.detail = detail
                self.headers = headers
                super().__init__(f"HTTP {status_code}: {detail}")

        class _Depends:
            def __init__(self, dependency=None):
                self.dependency = dependency

        class _APIRouter:
            def __init__(self, *a, prefix="", **kw):
                self.prefix = prefix
                self.routes = []

            def _reg(self, method, path):
                def dec(fn):
                    self.routes.append((method, self.prefix + path, fn))
                    return fn
                return dec

            def get(self, path, **kw): return self._reg("GET", path)
            def post(self, path, **kw): return self._reg("POST", path)
            def put(self, path, **kw): return self._reg("PUT", path)
            def delete(self, path, **kw): return self._reg("DELETE", path)

        class _JSONResponse:
            def __init__(self, content=None, status_code: int = 200, headers=None):
                self.content = content
                self.status_code = status_code
                self.headers = headers or {}

            def json(self):
                return self.content

        fa.APIRouter = _APIRouter
        fa.Depends = _Depends
        fa.HTTPException = _HTTPException
        fa.Query = lambda default=None, **kw: default
        fa.Request = type("Request", (), {})
        fa.Response = type("Response", (), {})
        fa.Header = lambda default=None, **kw: default
        fa.Cookie = lambda default=None, **kw: default
        fa_resp = types.ModuleType("fastapi.responses")
        fa_resp.JSONResponse = _JSONResponse
        fa_resp.PlainTextResponse = _JSONResponse
        fa_resp.RedirectResponse = _JSONResponse
        fa_resp.StreamingResponse = _JSONResponse
        sys.modules["fastapi"] = fa
        sys.modules["fastapi.responses"] = fa_resp


_ensure_optional_shims()

import fastapi  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine.api import console_api  # noqa: E402
from packages.spine.api.session import WitnessedOperator  # noqa: E402
from packages.spine.console import posture as posture_mod  # noqa: E402
from packages.spine.notify import freeze as freeze_mod  # noqa: E402
from packages.spine.tests import test_p3_two_human_dual_control as dc_tests  # noqa: E402
from packages.spine.tests.test_console_posture_attack_995 import _Between  # noqa: E402


T1 = "00000000-0000-4000-8000-000000000001"
EP1 = "11111111-1111-4111-8111-111111111111"
EP2 = "22222222-2222-4222-8222-222222222222"
NOW = datetime(2026, 12, 20, 12, 0, tzinfo=timezone.utc)


def _witnessed(handle: str) -> WitnessedOperator:
    return WitnessedOperator(
        operator_id=str(uuid.uuid4()),
        tenant_id=T1,
        handle=handle,
        display_name=f"Operator {handle}",
        campus="North Campus",
    )


def _response_payload(resp: object) -> object:
    raw = getattr(resp, "body", getattr(resp, "content", resp))
    if isinstance(raw, (bytes, bytearray)):
        return raw.decode("utf-8", errors="replace")
    return raw


class _ShieldAndFreezeFakeConn:
    """In-memory connection supporting `_forbid_shield_seat`, `set_freeze`,
    `review_freeze_reason`, and `read_send_posture` with full SQL capture."""

    def __init__(
        self,
        *,
        roles_by_handle: dict[str, list[str]],
        campus_frozen: bool = False,
        standing_episode: str = EP1,
        standing_actor: str = "dean-rivera",
        standing_reason: str = "water main break in north wing",
        situation_changed: bool = False,
    ):
        self.roles_by_handle = roles_by_handle
        self.campus_frozen = campus_frozen
        self.standing_episode = standing_episode
        self.standing_actor = standing_actor
        self.standing_reason = standing_reason
        self.situation_changed = situation_changed
        self.review_rows: list[tuple] = []
        self.sql_log: list[tuple[str, object]] = []
        self.autocommit = True
        self.closed = False
        self.broken = False
        self.info = types.SimpleNamespace(transaction_status=TransactionStatus.IDLE)

    @contextmanager
    def transaction(self):
        yield self

    def cursor(self):
        conn = self

        class _Cur:
            def __init__(self):
                self._one = None
                self._rows = []

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def execute(self, sql, params=None):
                compact = " ".join(str(sql).split())
                conn.sql_log.append((compact, params))
                if "SELECT spine.current_tenant()" in compact:
                    self._one = (T1,)
                    self._rows = [self._one]
                elif "FROM spine.operator_roles" in compact or "s.handle = %(h)s" in compact:
                    if isinstance(params, dict):
                        handle = params.get("h", "")
                    elif isinstance(params, tuple) and len(params) >= 2:
                        handle = params[1]
                    else:
                        handle = ""
                    rlist = conn.roles_by_handle.get(handle, [])
                    if "SELECT EXISTS" in compact or (
                        "shield_officer" in compact and "shield_backup" in compact
                    ):
                        is_shield = any(
                            r in ("shield_officer", "shield_backup") for r in rlist
                        )
                        self._one = (is_shield,)
                        self._rows = [self._one]
                    else:
                        self._rows = [(r,) for r in rlist]
                        self._one = self._rows[0] if self._rows else None
                elif compact.startswith("WITH fence AS") and "global_send_freeze" in compact:
                    self._one = (
                        False,
                        conn.campus_frozen,
                        NOW,
                        conn.standing_episode if conn.campus_frozen else None,
                        conn.standing_actor if conn.campus_frozen else None,
                        conn.standing_reason if conn.campus_frozen else None,
                        conn.situation_changed if conn.campus_frozen else False,
                        None,
                        "tenant" if conn.campus_frozen else None,
                        conn.standing_actor if conn.campus_frozen else None,
                        conn.standing_reason if conn.campus_frozen else None,
                        NOW if conn.campus_frozen else None,
                    )
                    self._rows = [self._one]
                elif (
                    "SELECT frozen, thrown_by, reason, updated_at FROM spine.tenant_send_freeze"
                    in compact
                ):
                    if conn.campus_frozen:
                        self._one = (True, conn.standing_actor, conn.standing_reason, NOW)
                    else:
                        self._one = None
                    self._rows = [self._one] if self._one else []
                elif "SELECT frozen FROM spine.tenant_send_freeze" in compact:
                    self._one = (conn.campus_frozen,)
                    self._rows = [self._one]
                elif "SELECT pg_advisory_xact_lock" in compact:
                    self._one = (None,)
                    self._rows = [self._one]
                elif (
                    "FROM spine.send_freeze_episodes e" in compact
                    and "e.situation_changed, r.decision, r.reason" in compact
                ):
                    self._one = (
                        conn.standing_episode,
                        conn.standing_actor,
                        conn.standing_reason,
                        NOW,
                        conn.situation_changed,
                        None,
                        None,
                    )
                    self._rows = [self._one]
                elif "FROM spine.send_freeze_episodes e" in compact:
                    self._one = (
                        conn.standing_episode,
                        conn.standing_actor,
                        conn.standing_reason,
                        NOW,
                    )
                    self._rows = [self._one]
                elif "SELECT episode_id::text FROM spine.send_freeze_episodes" in compact:
                    self._one = (conn.standing_episode,) if conn.campus_frozen else None
                    self._rows = [self._one] if self._one else []
                elif "SELECT set_config('app.freeze_actor'" in compact:
                    self._one = ("ok", "ok", "ok")
                    self._rows = [self._one]
                elif "INSERT INTO spine.tenant_send_freeze" in compact:
                    conn.campus_frozen = bool(params[1])
                    conn.standing_actor = params[2]
                    conn.standing_reason = params[3]
                    self._one = None
                    self._rows = []
                elif "INSERT INTO spine.send_freeze_reason_reviews" in compact:
                    conn.review_rows.append(params)
                    self._one = None
                    self._rows = []
                else:
                    raise AssertionError(f"Unexpected SQL in witness fake conn: {compact}")

            def fetchone(self):
                return self._one

            def fetchall(self):
                return list(self._rows)

        return _Cur()


class PR3766AdversarialAttackWitness(unittest.TestCase):
    """Four deterministic blocking defects in PR #3766 Round 4 (head 2a2d8403)."""

    def test_B1_set_freeze_must_not_break_existing_dual_control_zero_db_suite(self):
        """BLOCKING 1: `freeze.py:662-686` unconditionally executes
        `pg_advisory_xact_lock` on empty `tenant_send_freeze`, breaking 3
        existing zero-DB CI tests in `test_p3_two_human_dual_control.py`."""
        broken_tests = (
            "test_r3_p0_3_freeze_blocks_spine_app_platform_hijack_and_single_actor_lift",
            "test_r3_attacker_p0_3_set_freeze_rejects_non_bool_frozen_strings",
            "test_r2_p0_2_and_p2_8c_freeze_ruling_r2_uniform_and_shield_seat_barred",
        )
        suite = unittest.TestSuite(
            dc_tests.DualControlUnitTest(name) for name in broken_tests
        )
        result = unittest.TestResult()
        suite.run(result)
        details = [
            f"{t.id()}: {tb.strip().splitlines()[-1]}"
            for t, tb in (*result.failures, *result.errors)
        ]
        self.assertEqual(
            details,
            [],
            "PR #3766 broke existing zero-DB tests in test_p3_two_human_dual_control.py:\n  "
            + "\n  ".join(details),
        )

    def test_B2_test_console_freeze_D4_must_not_assert_gt_1_statement_on_single_cte_read(self):
        """BLOCKING 2: `test_console_freeze.py:1029` asserts
        `self.assertGreater(probe.statements, 1)` on `cls.conn` (`autocommit=True`
        at line 89), but PR #3766 collapsed `read_send_posture` to ONE single CTE
        statement (`posture.py:204-265, 408`) and `_read_snapshot` executes zero
        SQL on `autocommit=True` (`posture.py:151-153`)."""
        conn = _ShieldAndFreezeFakeConn(
            roles_by_handle={}, campus_frozen=True, situation_changed=True
        )
        probe = _Between(conn, after=0, act=lambda: None)
        p = posture_mod.read_send_posture(probe, tenant_id=T1)
        self.assertFalse(p.sends_open)
        self.assertEqual(
            probe.statements,
            1,
            "precondition: single-CTE read_send_posture on autocommit=True executes 1 statement",
        )

        src_path = REPO_ROOT / "packages/spine/tests/test_console_freeze.py"
        tree = ast.parse(src_path.read_text(encoding="utf-8"))
        d4_node = None
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.FunctionDef)
                and node.name
                == "test_D4_read_send_posture_never_tears_between_replaced_reason_and_pending"
            ):
                d4_node = node
                break
        self.assertIsNotNone(d4_node, "expected D4 test method in test_console_freeze.py")
        bad_assert_lines = []
        for node in ast.walk(d4_node):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr == "assertGreater"
                and len(node.args) == 2
                and isinstance(node.args[1], ast.Constant)
                and node.args[1].value == 1
                and "probe.statements" in ast.unparse(node.args[0])
            ):
                bad_assert_lines.append(node.lineno)
        self.assertEqual(
            bad_assert_lines,
            [],
            f"test_console_freeze.py:{bad_assert_lines} asserts `probe.statements > 1` "
            f"on autocommit=True `self.conn`, but `read_send_posture` executes "
            f"exactly {probe.statements} statement -> unconditional AssertionError: "
            "1 not greater than 1 in PG18 CI.",
        )

    def test_B3_ruling_140_shield_seats_barred_from_freeze_reason_and_switch_routes(self):
        """BLOCKING 3: Ruling 140 (`#2697`) forbids `shield_officer` and
        `shield_backup` from `GET /api/console/send-posture` (403 `shield_seat`),
        yet brand-new `POST /api/console/send-posture/freeze/reason` and
        `_move_switch` (`/freeze`, `/freeze/lift`) omit `_forbid_shield_seat`,
        leaking live `SendPosture` + `standing_freeze` on zero-mutation 409 and
        permitting shield seats to throw/lift freezes directly."""
        for shield_handle, shield_role in (
            ("shield-officer", "shield_officer"),
            ("shield-backup", "shield_backup"),
        ):
            op = _witnessed(shield_handle)

            ctrl_conn = _ShieldAndFreezeFakeConn(
                roles_by_handle={shield_handle: [shield_role]},
                campus_frozen=True,
            )

            @contextmanager
            def _ctrl_conn():
                yield ctrl_conn

            with (
                mock.patch.dict(os.environ, {"SPINE_TENANT_ID": T1}),
                mock.patch.object(console_api, "_conn", _ctrl_conn),
            ):
                with self.assertRaises(fastapi.HTTPException) as ctrl_exc:
                    console_api.console_send_posture(operator=op)
            self.assertEqual(ctrl_exc.exception.status_code, 403)
            self.assertEqual(ctrl_exc.exception.detail["code"], "shield_seat")

            reason_conn = _ShieldAndFreezeFakeConn(
                roles_by_handle={shield_handle: [shield_role]},
                campus_frozen=True,
            )

            @contextmanager
            def _reason_conn():
                yield reason_conn

            with self.subTest(seat=shield_handle, route="POST /freeze/reason"):
                with (
                    mock.patch.dict(os.environ, {"SPINE_TENANT_ID": T1}),
                    mock.patch.object(console_api, "_conn", _reason_conn),
                ):
                    with self.assertRaises(
                        fastapi.HTTPException,
                        msg=f"{shield_handle} was NOT refused 403 on POST /freeze/reason "
                        "(leaked live SendPosture/standing_freeze in 409 JSON)",
                    ) as exc:
                        resp = console_api.console_review_freeze_reason(
                            body=console_api.FreezeReasonIn(
                                freeze_episode=uuid.UUID(EP2),
                                decision="confirmed",
                            ),
                            operator=op,
                        )
                        self.fail(
                            f"{shield_handle} received HTTP {getattr(resp, 'status_code', 200)} "
                            f"from POST /freeze/reason instead of 403 shield_seat: "
                            f"{_response_payload(resp)}"
                        )
                self.assertEqual(exc.exception.status_code, 403)
                self.assertEqual(exc.exception.detail["code"], "shield_seat")

            lift_conn = _ShieldAndFreezeFakeConn(
                roles_by_handle={shield_handle: [shield_role]},
                campus_frozen=True,
            )

            @contextmanager
            def _lift_conn():
                yield lift_conn

            with self.subTest(seat=shield_handle, route="POST /freeze/lift"):
                with (
                    mock.patch.dict(os.environ, {"SPINE_TENANT_ID": T1}),
                    mock.patch.object(console_api, "_conn", _lift_conn),
                ):
                    with self.assertRaises(fastapi.HTTPException) as exc:
                        resp = console_api.console_lift_freeze(
                            body=console_api.LiftIn(
                                reason="probing send posture",
                                freeze_episode=uuid.UUID(EP2),
                            ),
                            operator=op,
                        )
                        self.fail(
                            f"{shield_handle} received HTTP {getattr(resp, 'status_code', 200)} "
                            f"from POST /freeze/lift instead of 403 shield_seat: "
                            f"{_response_payload(resp)}"
                        )
                self.assertEqual(exc.exception.status_code, 403)
                self.assertEqual(exc.exception.detail["code"], "shield_seat")

            throw_conn = _ShieldAndFreezeFakeConn(
                roles_by_handle={shield_handle: [shield_role]},
                campus_frozen=False,
            )

            @contextmanager
            def _throw_conn():
                yield throw_conn

            with self.subTest(seat=shield_handle, route="POST /freeze"):
                with (
                    mock.patch.dict(os.environ, {"SPINE_TENANT_ID": T1}),
                    mock.patch.object(console_api, "_conn", _throw_conn),
                ):
                    with self.assertRaises(fastapi.HTTPException) as exc:
                        console_api.console_throw_freeze(
                            body=console_api.FreezeIn(reason="shield seat attempting stop"),
                            operator=op,
                        )
                        self.fail(
                            f"{shield_handle} threw campus freeze (campus_frozen="
                            f"{throw_conn.campus_frozen}) instead of 403 shield_seat"
                        )
                self.assertEqual(exc.exception.status_code, 403)
                self.assertEqual(exc.exception.detail["code"], "shield_seat")
                self.assertFalse(throw_conn.campus_frozen)

    def test_B4_review_freeze_reason_rejects_invisible_blank_fillers_like_set_freeze(self):
        """BLOCKING 4: `set_freeze` (`freeze.py:57-90`, #3135) refuses Unicode
        invisible blank fillers (`\\u2800`, `\\u3164`, `\\uffa0`, `\\u115f`,
        `\\u1160`) and split-witness pairs (`\\u200b\\u2800`, `\\u00ad\\U00013441`,
        `\\ue000\\u2800`). Brand-new `review_freeze_reason` (`freeze.py:777-788`)
        and `POST /freeze/reason` (`console_api.py:2955-2966`) admit them,
        permanently blanking the standing freeze reason in append-only
        `spine.send_freeze_reason_reviews` (and 0164's `spine.is_visible_text`
        CHECK also admits them)."""
        blanks = {
            "BRAILLE_BLANK": "\u2800",
            "HANGUL_FILLER": "\u3164",
            "HALFWIDTH_HANGUL_FILLER": "\uffa0",
            "HANGUL_CHOSEONG_FILLER": "\u115f",
            "HANGUL_JUNGSEONG_FILLER": "\u1160",
            "ZWSP_PLUS_BRAILLE": "\u200b\u2800",
            "SHY_PLUS_HIEROGLYPH_BLANK": "\u00ad\U00013441",
            "PUA_PLUS_BRAILLE": "\ue000\u2800",
        }
        ctrl_conn = _ShieldAndFreezeFakeConn(
            roles_by_handle={"dean-rivera": ["approver"]},
            campus_frozen=True,
            standing_episode=EP1,
            standing_actor="dean-rivera",
            situation_changed=True,
        )
        freeze_mod.review_freeze_reason(
            ctrl_conn,
            tenant_id=T1,
            actor_ref="dean-rivera",
            episode_id=EP1,
            decision="replaced",
            reason="confirmed real hazard\u200b",
        )
        self.assertEqual(len(ctrl_conn.review_rows), 1)

        op = _witnessed("dean-rivera")
        for label, blank in blanks.items():
            with self.assertRaises(ValueError):
                freeze_mod._validate_freeze_actor_and_reason(
                    actor_ref="dean-rivera", reason=blank
                )

            with self.subTest(layer="review_freeze_reason", char=label):
                conn = _ShieldAndFreezeFakeConn(
                    roles_by_handle={"dean-rivera": ["approver"]},
                    campus_frozen=True,
                    standing_episode=EP1,
                    standing_actor="dean-rivera",
                    situation_changed=True,
                )
                try:
                    freeze_mod.review_freeze_reason(
                        conn,
                        tenant_id=T1,
                        actor_ref="dean-rivera",
                        episode_id=EP1,
                        decision="replaced",
                        reason=blank,
                    )
                except ValueError:
                    pass
                else:
                    self.fail(
                        f"review_freeze_reason accepted invisible blank {label} ({blank!r}) "
                        f"and inserted {conn.review_rows}"
                    )
                self.assertEqual(conn.review_rows, [])

            with self.subTest(layer="POST /freeze/reason", char=label):
                conn = _ShieldAndFreezeFakeConn(
                    roles_by_handle={"dean-rivera": ["approver"]},
                    campus_frozen=True,
                    standing_episode=EP1,
                    standing_actor="dean-rivera",
                    situation_changed=True,
                )

                @contextmanager
                def _api_conn():
                    yield conn

                with (
                    mock.patch.dict(os.environ, {"SPINE_TENANT_ID": T1}),
                    mock.patch.object(console_api, "_conn", _api_conn),
                ):
                    try:
                        resp = console_api.console_review_freeze_reason(
                            body=console_api.FreezeReasonIn(
                                freeze_episode=uuid.UUID(EP1),
                                decision="replaced",
                                reason=blank,
                            ),
                            operator=op,
                        )
                    except fastapi.HTTPException as exc:
                        self.assertEqual(exc.status_code, 422)
                    else:
                        self.fail(
                            f"POST /freeze/reason accepted invisible blank {label} ({blank!r}) "
                            f"with {type(resp).__name__} and inserted {conn.review_rows}"
                        )
                    self.assertEqual(conn.review_rows, [])


if __name__ == "__main__":
    unittest.main()
