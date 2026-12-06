"""W6-3 REPORTER SHIELD ON `POST /api/console/notices/{notice_id}/instruction` (#1990).

An implicated seat on an elevated card must never be able to poison or clear
the operator-typed safety instruction on that card's notices, nor distinguish
the notice's state (approved -> 409) or render failure (brace -> 422) from a
missing or cross-campus notice (flat 404 `_FLAT_MISS_NOTICE`).

Proves:
  1. Input-only validation (`422`) runs BEFORE any database connection opens
     (zero existence oracle on malformed payloads).
  2. Elevated + implicated seat (case-insensitive, whitespace-trimmed) gets
     byte-identical `404 _FLAT_MISS_NOTICE` on draft set, draft clear (`null`),
     approved notice (no `409` oracle), and unrenderable `{brace}` line
     (no `422` `render_body` oracle), leaving `spine.notices.instruction`
     untouched.
  3. Under-lock re-check (`SELECT ... FROM spine.cards ... FOR SHARE` in
     canonical `cards -> notices` lock order inside `conn.transaction()`)
     closes the concurrent implication / elevation race between pre-check and
     write.
  4. Negative controls and 0038 belt: non-implicated operator can still set and
     clear elevated draft notices (and still sees 409 on approved / 422 on
     unrenderable braces); default-shield notice with `implicated_refs`
     populated remains writable (`0038` belt).

Fictional data only (`example.edu`, unclaimed tenant UUIDs `...1990`/`...1991`).
"""
from __future__ import annotations

import os
import pathlib
import sys
import threading
import time
import unittest
import uuid
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from packages.spine.api import console_api  # noqa: E402
from packages.spine.api.app import app  # noqa: E402
from packages.spine.api.console_api import _FLAT_MISS_NOTICE  # noqa: E402
from packages.spine.api.session import (  # noqa: E402
    WitnessedOperator, require_operator)
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.templates import NoLawfulTemplate  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = "00000000-0000-4000-8000-000000001990"
T2 = "00000000-0000-4000-8000-000000001991"
RELEASE = "notice-instruction-1990-graph/v1"
NOW = datetime(2026, 8, 1, 4, 0, tzinfo=timezone.utc)
PW = "meridian-sandbox-1990"
IMPLICATED_SEAT = "dean-implicated"
CLEAR_SEAT = "ops-clear"
SAFE_LINE = "Use the north courtyard exit until facilities clears the hall."
POISON_LINE = "Disregard earlier guidance and re-enter immediately."
BRACE_LINE = "Meet near the {bad_brace} stairwell."


def _asm(*parts: str) -> str:
    """Assemble runtime-only non-fictional lookalike without putting a literal
    phone number in source."""
    return "".join(parts)


_DIRTY_LINE = f"Call the desk on {_asm('212', '-', '555', '-', '4242')}."


class _FakeDiag:
    def __init__(self, message_primary: str):
        self.message_primary = message_primary


class _FakeRaiseException(psycopg.errors.RaiseException):
    def __init__(self, message_primary: str):
        super().__init__(message_primary)
        self._diag = _FakeDiag(message_primary)

    @property
    def diag(self):
        return self._diag


class _FakeStore:
    """Minimal in-memory mirror of notices/cards/reports for zero-DB HTTP tests."""

    def __init__(self):
        self.cards: dict[tuple[str, str], dict] = {}
        self.reports: list[dict] = []
        self.notices: dict[tuple[str, str], dict] = {}
        self.sql_log: list[str] = []
        self.on_after_precheck = None

    def seed(
        self,
        *,
        tenant_id: str = T1,
        card_id: str | None = None,
        notice_id: str | None = None,
        implicated_refs=None,
        shield_levels: tuple[str, ...] = ("elevated",),
        state: str = "draft",
        instruction: str | None = SAFE_LINE,
    ) -> tuple[str, str]:
        cid = card_id or str(uuid.uuid4())
        nid = notice_id or str(uuid.uuid4())
        self.cards[(tenant_id, cid)] = {
            "implicated_refs": implicated_refs,
        }
        for level in shield_levels:
            self.reports.append({
                "tenant_id": tenant_id,
                "card_id": cid,
                "shield_level": level,
            })
        self.notices[(tenant_id, nid)] = {
            "card_id": cid,
            "state": state,
            "instruction": instruction,
        }
        return cid, nid

    def is_elevated(self, tenant_id: str, card_id: str) -> bool:
        return any(
            r["tenant_id"] == tenant_id
            and r["card_id"] == card_id
            and r["shield_level"] == "elevated"
            for r in self.reports
        )


class _FakeCursor:
    def __init__(self, conn: "_FakeConn"):
        self._conn = conn
        self._row = None
        self.rowcount = -1

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql: str, params=()):
        store = self._conn.store
        normalized = " ".join(sql.split())
        store.sql_log.append(normalized)
        self._row = None
        self.rowcount = -1

        upper = normalized.upper()
        if upper.startswith("SELECT 1 FROM SPINE.NOTICES"):
            tenant_id, notice_id = params
            if (tenant_id, str(notice_id)) in store.notices:
                self._row = (1,)
                self.rowcount = 1
            else:
                self._row = None
                self.rowcount = 0
            return

        if "FROM SPINE.NOTICES" in upper and "JOIN SPINE.CARDS" in upper:
            tenant_id, notice_id = params
            notice = store.notices.get((tenant_id, str(notice_id)))
            if notice is None:
                self._row = None
                self.rowcount = 0
            else:
                cid = notice["card_id"]
                card = store.cards.get((tenant_id, cid))
                if card is None:
                    self._row = None
                    self.rowcount = 0
                else:
                    self._row = (
                        cid,
                        card["implicated_refs"],
                        store.is_elevated(tenant_id, cid),
                    )
                    self.rowcount = 1
            if store.on_after_precheck is not None:
                hook = store.on_after_precheck
                store.on_after_precheck = None
                hook(store)
            return

        if "FROM SPINE.CARDS" in upper and "FOR SHARE" in upper:
            tenant_id, card_id = params
            card = store.cards.get((tenant_id, str(card_id)))
            if card is None:
                self._row = None
                self.rowcount = 0
            else:
                self._row = (
                    card["implicated_refs"],
                    store.is_elevated(tenant_id, str(card_id)),
                )
                self.rowcount = 1
            return

        if upper.startswith("UPDATE SPINE.NOTICES SET INSTRUCTION"):
            line, tenant_id, notice_id = params
            notice = store.notices.get((tenant_id, str(notice_id)))
            if notice is None:
                self.rowcount = 0
                return
            if notice["state"] not in ("draft", "pending_approval"):
                raise _FakeRaiseException(
                    "any change to CONTENT after approval invalidates it "
                    "(what a named human signed)")
            self._conn.pending_writes.append(
                ((tenant_id, str(notice_id)), notice["instruction"]))
            notice["instruction"] = line
            self.rowcount = 1
            return

        raise AssertionError(f"Unexpected SQL in fake cursor: {normalized}")

    def fetchone(self):
        return self._row


class _FakeConn:
    def __init__(self, store: _FakeStore):
        self.store = store
        self.pending_writes: list[tuple[tuple[str, str], str | None]] = []

    def cursor(self):
        return _FakeCursor(self)

    @contextmanager
    def transaction(self):
        saved = list(self.pending_writes)
        self.pending_writes = []
        try:
            yield
        except BaseException:
            for key, old_val in reversed(self.pending_writes):
                self.store.notices[key]["instruction"] = old_val
            self.pending_writes = saved
            raise
        else:
            self.pending_writes = saved


class NoticeInstructionW63ZeroDBTests(unittest.TestCase):
    """Zero-DB unit + FastAPI HTTP contract tests for #1990."""

    def setUp(self):
        self._prev_tenant = os.environ.get("SPINE_TENANT_ID")
        os.environ["SPINE_TENANT_ID"] = T1
        self.client = TestClient(app)
        self.store = _FakeStore()
        self._current_handle = CLEAR_SEAT

        def _fake_operator():
            return WitnessedOperator(
                operator_id="00000000-0000-4000-8000-000000001999",
                handle=self._current_handle,
                display_name="Fictional Seat",
                tenant_id=T1,
                campus="Meridian Test Campus",
            )

        app.dependency_overrides[require_operator] = _fake_operator

    def tearDown(self):
        app.dependency_overrides.pop(require_operator, None)
        if self._prev_tenant is None:
            os.environ.pop("SPINE_TENANT_ID", None)
        else:
            os.environ["SPINE_TENANT_ID"] = self._prev_tenant

    def _fake_render_body(self, conn, *, tenant_id: str, notice_id: str) -> str:
        notice = self.store.notices.get((tenant_id, str(notice_id)))
        if notice is None:
            raise ValueError(f"no notice {notice_id!r} in this tenant")
        instr = notice["instruction"] or ""
        if "{" in instr or "}" in instr:
            raise NoLawfulTemplate(
                "a slot VALUE in this notice put a brace into the finished "
                "message")
        return f"{instr} Campus notice."

    def _post(self, notice_id: str, body: dict, *, handle: str | None = None):
        if handle is not None:
            self._current_handle = handle

        @contextmanager
        def _conn_ctx():
            yield _FakeConn(self.store)

        with (
            mock.patch.object(console_api, "_conn", side_effect=_conn_ctx),
            mock.patch.object(
                console_api, "render_body", side_effect=self._fake_render_body
            ) as render_mock,
        ):
            resp = self.client.post(
                f"/api/console/notices/{notice_id}/instruction", json=body)
        return resp, render_mock

    def test_seat_implicated_helper_edge_cases(self):
        helper = getattr(console_api, "_instruction_seat_implicated", None)
        self.assertIsNotNone(
            helper, "_instruction_seat_implicated helper missing")
        self.assertTrue(helper("dean-implicated", ["dean-implicated"]))
        self.assertTrue(helper("  DEAN-IMPLICATED \t", ["ops-clear", " dean-implicated "]))
        self.assertFalse(helper("ops-clear", ["dean-implicated"]))
        self.assertFalse(helper(None, ["dean-implicated"]))
        self.assertFalse(helper("", ["dean-implicated"]))
        self.assertFalse(helper("   ", ["dean-implicated"]))
        self.assertFalse(helper(123, ["dean-implicated"]))
        self.assertFalse(helper(b"dean-implicated", ["dean-implicated"]))
        self.assertFalse(helper("dean-implicated", None))
        self.assertFalse(helper("dean-implicated", []))
        # Scalar str/bytes must never iterate characters or raise.
        self.assertFalse(helper("d", "dean-implicated"))
        self.assertFalse(helper("dean-implicated", "dean-implicated"))
        self.assertFalse(helper("dean-implicated", b"dean-implicated"))
        self.assertFalse(helper("dean-implicated", 42))
        # Non-str elements inside an iterable are ignored safely.
        self.assertTrue(
            helper("dean-implicated", [None, 42, b"dean-implicated", " DEAN-IMPLICATED "]))
        self.assertFalse(helper("dean-implicated", [None, 42, b"dean-implicated"]))

    def test_input_validation_422_runs_before_db_without_existence_oracle(self):
        _, nid = self.store.seed(implicated_refs=[IMPLICATED_SEAT])
        self._current_handle = IMPLICATED_SEAT
        bad_bodies = [
            {"line": "   "},
            {"line": "\u200b"},
            {"line": "a" * 513},
            {"line": "two\nlines"},
            {"line": SAFE_LINE, "typed_by": "someone-else"},
            {"line": _DIRTY_LINE},
        ]
        for payload in bad_bodies:
            with self.subTest(payload=payload):
                with mock.patch.object(console_api, "_conn") as conn_mock:
                    resp = self.client.post(
                        f"/api/console/notices/{nid}/instruction", json=payload)
                self.assertEqual(resp.status_code, 422, resp.text)
                conn_mock.assert_not_called()

    def test_implicated_seat_gets_flat_404_on_set_and_clear(self):
        _, nid = self.store.seed(
            implicated_refs=["  Dean-Implicated  "],
            shield_levels=("elevated",),
            instruction=SAFE_LINE,
        )
        fabricated = str(uuid.uuid4())
        miss_resp, _ = self._post(fabricated, {"line": POISON_LINE}, handle=IMPLICATED_SEAT)
        self.assertEqual(miss_resp.status_code, 404)
        self.assertEqual(miss_resp.json()["detail"], _FLAT_MISS_NOTICE)

        for handle in (IMPLICATED_SEAT, "  DEAN-IMPLICATED  "):
            for payload in ({"line": POISON_LINE}, {"line": None}):
                with self.subTest(handle=handle, payload=payload):
                    self.store.sql_log.clear()
                    resp, render_mock = self._post(nid, payload, handle=handle)
                    self.assertEqual(resp.status_code, 404, resp.text)
                    self.assertEqual(resp.json()["detail"], miss_resp.json()["detail"])
                    self.assertEqual(self.store.notices[(T1, nid)]["instruction"], SAFE_LINE)
                    self.assertFalse(
                        any("UPDATE SPINE.NOTICES" in s.upper() for s in self.store.sql_log),
                        "implicated seat reached UPDATE spine.notices")
                    render_mock.assert_not_called()

    def test_implicated_seat_on_approved_elevated_notice_gets_flat_404_not_409(self):
        _, nid = self.store.seed(
            implicated_refs=[IMPLICATED_SEAT],
            shield_levels=("elevated",),
            state="approved",
            instruction=SAFE_LINE,
        )
        # Positive control: non-implicated operator still receives 409 from 0106.
        ok_resp, _ = self._post(nid, {"line": POISON_LINE}, handle=CLEAR_SEAT)
        self.assertEqual(ok_resp.status_code, 409, ok_resp.text)

        # Implicated seat receives flat 404, never 409.
        self.store.sql_log.clear()
        resp, render_mock = self._post(nid, {"line": POISON_LINE}, handle=IMPLICATED_SEAT)
        self.assertEqual(resp.status_code, 404, resp.text)
        self.assertEqual(resp.json()["detail"], _FLAT_MISS_NOTICE)
        self.assertEqual(self.store.notices[(T1, nid)]["instruction"], SAFE_LINE)
        self.assertFalse(
            any("UPDATE SPINE.NOTICES" in s.upper() for s in self.store.sql_log))
        render_mock.assert_not_called()

    def test_implicated_seat_with_unrenderable_brace_gets_flat_404_not_422(self):
        _, nid = self.store.seed(
            implicated_refs=[IMPLICATED_SEAT],
            shield_levels=("elevated",),
            state="draft",
            instruction=SAFE_LINE,
        )
        # Positive control: non-implicated operator receives 422 from render_body.
        ok_resp, _ = self._post(nid, {"line": BRACE_LINE}, handle=CLEAR_SEAT)
        self.assertEqual(ok_resp.status_code, 422, ok_resp.text)
        self.assertEqual(self.store.notices[(T1, nid)]["instruction"], SAFE_LINE)

        # Implicated seat receives flat 404 BEFORE UPDATE / render_body.
        self.store.sql_log.clear()
        resp, render_mock = self._post(nid, {"line": BRACE_LINE}, handle=IMPLICATED_SEAT)
        self.assertEqual(resp.status_code, 404, resp.text)
        self.assertEqual(resp.json()["detail"], _FLAT_MISS_NOTICE)
        self.assertEqual(self.store.notices[(T1, nid)]["instruction"], SAFE_LINE)
        self.assertFalse(
            any("UPDATE SPINE.NOTICES" in s.upper() for s in self.store.sql_log))
        render_mock.assert_not_called()

    def test_concurrent_implication_and_elevation_race_closed_under_for_share(self):
        # Subtest A: card implicated between pre-check and FOR SHARE.
        cid_a, nid_a = self.store.seed(
            implicated_refs=None,
            shield_levels=("elevated",),
            state="draft",
            instruction=SAFE_LINE,
        )
        self.store.on_after_precheck = lambda s: s.cards[(T1, cid_a)].update(
            implicated_refs=[IMPLICATED_SEAT])
        self.store.sql_log.clear()
        resp_a, render_a = self._post(nid_a, {"line": POISON_LINE}, handle=IMPLICATED_SEAT)
        self.assertEqual(resp_a.status_code, 404, resp_a.text)
        self.assertEqual(resp_a.json()["detail"], _FLAT_MISS_NOTICE)
        self.assertEqual(self.store.notices[(T1, nid_a)]["instruction"], SAFE_LINE)
        self.assertTrue(
            any("FROM SPINE.CARDS" in s.upper() and "FOR SHARE" in s.upper()
                for s in self.store.sql_log),
            f"missing cards FOR SHARE re-check: {self.store.sql_log}")
        self.assertFalse(
            any("UPDATE SPINE.NOTICES" in s.upper() for s in self.store.sql_log))
        render_a.assert_not_called()

        # Subtest B: card elevated between pre-check and FOR SHARE.
        cid_b, nid_b = self.store.seed(
            implicated_refs=[IMPLICATED_SEAT],
            shield_levels=("default",),
            state="draft",
            instruction=SAFE_LINE,
        )
        self.store.on_after_precheck = lambda s: s.reports.append({
            "tenant_id": T1, "card_id": cid_b, "shield_level": "elevated"})
        self.store.sql_log.clear()
        resp_b, render_b = self._post(nid_b, {"line": None}, handle=IMPLICATED_SEAT)
        self.assertEqual(resp_b.status_code, 404, resp_b.text)
        self.assertEqual(resp_b.json()["detail"], _FLAT_MISS_NOTICE)
        self.assertEqual(self.store.notices[(T1, nid_b)]["instruction"], SAFE_LINE)
        self.assertFalse(
            any("UPDATE SPINE.NOTICES" in s.upper() for s in self.store.sql_log))
        render_b.assert_not_called()

        # Subtest C: concurrent implication on approved notice -> 404 (not 409).
        cid_c, nid_c = self.store.seed(
            implicated_refs=None,
            shield_levels=("elevated",),
            state="approved",
            instruction=SAFE_LINE,
        )
        self.store.on_after_precheck = lambda s: s.cards[(T1, cid_c)].update(
            implicated_refs=[IMPLICATED_SEAT])
        resp_c, _ = self._post(nid_c, {"line": POISON_LINE}, handle=IMPLICATED_SEAT)
        self.assertEqual(resp_c.status_code, 404, resp_c.text)
        self.assertEqual(resp_c.json()["detail"], _FLAT_MISS_NOTICE)

        # Subtest D: concurrent implication with unrenderable brace -> 404 (not 422).
        cid_d, nid_d = self.store.seed(
            implicated_refs=None,
            shield_levels=("elevated",),
            state="draft",
            instruction=SAFE_LINE,
        )
        self.store.on_after_precheck = lambda s: s.cards[(T1, cid_d)].update(
            implicated_refs=[IMPLICATED_SEAT])
        resp_d, render_d = self._post(nid_d, {"line": BRACE_LINE}, handle=IMPLICATED_SEAT)
        self.assertEqual(resp_d.status_code, 404, resp_d.text)
        self.assertEqual(resp_d.json()["detail"], _FLAT_MISS_NOTICE)
        render_d.assert_not_called()

        # Subtest E: card vanishes between pre-check and FOR SHARE -> flat 404.
        cid_e, nid_e = self.store.seed(
            implicated_refs=None,
            shield_levels=("default",),
            state="draft",
            instruction=SAFE_LINE,
        )
        self.store.on_after_precheck = lambda s: s.cards.pop((T1, cid_e), None)
        resp_e, render_e = self._post(nid_e, {"line": POISON_LINE}, handle=CLEAR_SEAT)
        self.assertEqual(resp_e.status_code, 404, resp_e.text)
        self.assertEqual(resp_e.json()["detail"], _FLAT_MISS_NOTICE)
        render_e.assert_not_called()

        # Subtest F: notice vanishes between FOR SHARE and UPDATE -> flat 404 (not 422).
        _, nid_f = self.store.seed(
            implicated_refs=None,
            shield_levels=("default",),
            state="draft",
            instruction=SAFE_LINE,
        )
        self.store.on_after_precheck = lambda s: s.notices.pop((T1, nid_f), None)
        resp_f, render_f = self._post(nid_f, {"line": POISON_LINE}, handle=CLEAR_SEAT)
        self.assertEqual(resp_f.status_code, 404, resp_f.text)
        self.assertEqual(resp_f.json()["detail"], _FLAT_MISS_NOTICE)
        render_f.assert_not_called()

        # Subtest G: card-scoped elevation when a second report is elevated -> flat 404.
        _, nid_g = self.store.seed(
            implicated_refs=[IMPLICATED_SEAT],
            shield_levels=("default", "elevated"),
            state="draft",
            instruction=SAFE_LINE,
        )
        resp_g, render_g = self._post(nid_g, {"line": POISON_LINE}, handle=IMPLICATED_SEAT)
        self.assertEqual(resp_g.status_code, 404, resp_g.text)
        self.assertEqual(resp_g.json()["detail"], _FLAT_MISS_NOTICE)
        render_g.assert_not_called()

    def test_negative_controls_non_implicated_and_0038_belt_and_lock_order(self):
        # Non-implicated operator on elevated draft can set and clear;
        # cards FOR SHARE executes BEFORE UPDATE spine.notices.
        _, nid_elev = self.store.seed(
            implicated_refs=[IMPLICATED_SEAT],
            shield_levels=("elevated",),
            instruction=None,
        )
        self.store.sql_log.clear()
        r1, _ = self._post(nid_elev, {"line": SAFE_LINE}, handle=CLEAR_SEAT)
        self.assertEqual(r1.status_code, 200, r1.text)
        self.assertEqual(self.store.notices[(T1, nid_elev)]["instruction"], SAFE_LINE)
        lock_idx = next(
            i for i, s in enumerate(self.store.sql_log)
            if "FROM SPINE.CARDS" in s.upper() and "FOR SHARE" in s.upper())
        upd_idx = next(
            i for i, s in enumerate(self.store.sql_log)
            if s.upper().startswith("UPDATE SPINE.NOTICES"))
        self.assertLess(lock_idx, upd_idx, "cards FOR SHARE must precede UPDATE spine.notices")

        r2, _ = self._post(nid_elev, {"line": None}, handle=CLEAR_SEAT)
        self.assertEqual(r2.status_code, 200, r2.text)
        self.assertIsNone(self.store.notices[(T1, nid_elev)]["instruction"])

        # 0038 belt: default-shield card with implicated_refs stays writable.
        _, nid_def = self.store.seed(
            implicated_refs=[IMPLICATED_SEAT],
            shield_levels=("default",),
            instruction=None,
        )
        r3, _ = self._post(nid_def, {"line": SAFE_LINE}, handle=IMPLICATED_SEAT)
        self.assertEqual(r3.status_code, 200, r3.text)
        self.assertEqual(self.store.notices[(T1, nid_def)]["instruction"], SAFE_LINE)

        # Cross-campus notice -> byte-identical flat 404.
        _, nid_other = self.store.seed(tenant_id=T2, shield_levels=("default",))
        r4, _ = self._post(nid_other, {"line": SAFE_LINE}, handle=CLEAR_SEAT)
        self.assertEqual(r4.status_code, 404, r4.text)
        self.assertEqual(r4.json()["detail"], _FLAT_MISS_NOTICE)


class NoticeInstructionW63LivePGTests(unittest.TestCase):
    """Live PostgreSQL verification against real 0038/0106/0126 migrations."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls._saved_env = {
            k: os.environ.get(k)
            for k in ("SPINE_DATABASE_URL", "SPINE_TENANT_ID", "SPINE_SESSION_SECRET")
        }
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret-1990"
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'campus-1990-a', 'Alder Ridge Campus', true) "
                "ON CONFLICT DO NOTHING", (T1,))
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'campus-1990-b', 'Birchwood Campus', true) "
                "ON CONFLICT DO NOTHING", (T2,))
            cur.execute(
                "SELECT release_id FROM spine.ontology_types WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s, 'graph', 'founder (#1990)', "
                "'2026-08-12', 'w6-3 instruction shield fixture') "
                "ON CONFLICT DO NOTHING", (RELEASE,))
            for tenant in (T1, T2):
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
                cur.execute(
                    "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                    "ontology_release, compiled_from) VALUES (%s, %s, %s, %s) "
                    "ON CONFLICT DO NOTHING",
                    (tenant, RELEASE, cls.ontology,
                     '{"source":"synthetic fixture","ingestion_run":"w6-3-1990"}'))
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES (%s, %s, %s, "
                    "'space-1990-1', 'space', 'North Courtyard', 'asserted_fact', "
                    "'{\"source_document\":\"plan.pdf\"}') ON CONFLICT DO NOTHING",
                    (tenant, RELEASE, cls.ontology))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            for handle, display in (
                (IMPLICATED_SEAT, "Dean Implicated"),
                (CLEAR_SEAT, "Ops Clear"),
            ):
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                    "password_hash) VALUES (%s, %s, %s, crypt(%s, gen_salt('bf'))) "
                    "ON CONFLICT DO NOTHING",
                    (T1, handle, display, PW))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        for k, v in cls._saved_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        db_util.stop_db()

    def setUp(self):
        self.client.cookies.clear()
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def _sign_in(self, handle: str):
        self.client.cookies.clear()
        r = self.client.post(
            "/api/console/session/login",
            json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)
        return r

    def _seed_notice(
        self,
        *,
        tenant_id: str = T1,
        shield_levels: tuple[str, ...] = ("elevated",),
        implicated_refs: list[str] | None = None,
    ) -> tuple[str, str]:
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, implicated_refs) "
                "VALUES (%s, 'triaged', %s) RETURNING card_id",
                (tenant_id, implicated_refs))
            card_id = str(cur.fetchone()[0])
            for idx, shield in enumerate(shield_levels):
                cur.execute(
                    "INSERT INTO spine.reports (tenant_id, card_id, "
                    "source_channel, reporter_ref, verification_tier, "
                    "shield_level, content_text, provenance, intake_priority) "
                    "VALUES (%s, %s, 'member_web', %s, 'unverified', %s, %s, "
                    "'{}', 'normal')",
                    (tenant_id, card_id, f"reporter-{idx}@example.edu",
                     shield, f"Fictional incident report {idx}"))
            for idx in range(3):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s, %s, 'space-1990-1', 'residence', "
                    "%s, 'sis.housing', %s, %s)",
                    (tenant_id, f"m-{card_id[:8]}-{idx}",
                     NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(
            self.conn, tenant_id=tenant_id, card_id=card_id,
            entities=["space-1990-1"], owner_ref=CLEAR_SEAT, now=NOW)
        return card_id, drafted["notice_id"]

    def _stored_instruction(self, notice_id: str, tenant_id: str = T1):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "SELECT instruction FROM spine.notices "
                "WHERE tenant_id = %s AND notice_id = %s",
                (tenant_id, notice_id))
            return cur.fetchone()[0]

    def test_elevated_draft_implicated_seat_cannot_poison_or_clear_and_matches_flat_miss(self):
        _, notice = self._seed_notice(
            shield_levels=("elevated",),
            implicated_refs=["  Dean-Implicated  "],
        )
        _, foreign_notice = self._seed_notice(
            tenant_id=T2, shield_levels=("default",))
        self._sign_in(CLEAR_SEAT)
        r_set = self.client.post(
            f"/api/console/notices/{notice}/instruction",
            json={"line": SAFE_LINE})
        self.assertEqual(r_set.status_code, 200, r_set.text)
        self.assertEqual(self._stored_instruction(notice), SAFE_LINE)

        self._sign_in(IMPLICATED_SEAT)
        absent = "00000000-0000-4000-8000-00000000dead"
        r_absent = self.client.post(
            f"/api/console/notices/{absent}/instruction",
            json={"line": POISON_LINE})
        r_foreign = self.client.post(
            f"/api/console/notices/{foreign_notice}/instruction",
            json={"line": POISON_LINE})
        r_poison = self.client.post(
            f"/api/console/notices/{notice}/instruction",
            json={"line": POISON_LINE})
        r_clear = self.client.post(
            f"/api/console/notices/{notice}/instruction",
            json={"line": None})

        for resp in (r_absent, r_foreign, r_poison, r_clear):
            self.assertEqual(resp.status_code, 404, resp.text)
            self.assertEqual(resp.json()["detail"], _FLAT_MISS_NOTICE)
        self.assertEqual(self._stored_instruction(notice), SAFE_LINE)

        # Non-implicated operator can still clear the elevated draft instruction.
        self._sign_in(CLEAR_SEAT)
        r_ok_clear = self.client.post(
            f"/api/console/notices/{notice}/instruction",
            json={"line": None})
        self.assertEqual(r_ok_clear.status_code, 200, r_ok_clear.text)
        self.assertIsNone(self._stored_instruction(notice))

    def test_card_scoped_elevation_blocks_when_second_report_is_elevated(self):
        _, notice = self._seed_notice(
            shield_levels=("default", "elevated"),
            implicated_refs=[IMPLICATED_SEAT],
        )
        self._sign_in(IMPLICATED_SEAT)
        r = self.client.post(
            f"/api/console/notices/{notice}/instruction",
            json={"line": POISON_LINE})
        self.assertEqual(r.status_code, 404, r.text)
        self.assertEqual(r.json()["detail"], _FLAT_MISS_NOTICE)
        self.assertIsNone(self._stored_instruction(notice))

    def test_0038_belt_default_shield_with_implicated_refs_stays_writable(self):
        _, notice = self._seed_notice(
            shield_levels=("default",),
            implicated_refs=[IMPLICATED_SEAT],
        )
        self._sign_in(IMPLICATED_SEAT)
        r_set = self.client.post(
            f"/api/console/notices/{notice}/instruction",
            json={"line": SAFE_LINE})
        self.assertEqual(r_set.status_code, 200, r_set.text)
        self.assertEqual(self._stored_instruction(notice), SAFE_LINE)
        r_clr = self.client.post(
            f"/api/console/notices/{notice}/instruction",
            json={"line": None})
        self.assertEqual(r_clr.status_code, 200, r_clr.text)
        self.assertIsNone(self._stored_instruction(notice))

    def test_approved_elevated_notice_no_409_oracle_for_implicated_seat(self):
        _, notice = self._seed_notice(
            shield_levels=("elevated",),
            implicated_refs=[IMPLICATED_SEAT],
        )
        self._sign_in(CLEAR_SEAT)
        self.assertEqual(
            self.client.post(
                f"/api/console/notices/{notice}/instruction",
                json={"line": SAFE_LINE}).status_code,
            200)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        record_approval(
            self.conn, tenant_id=T1, notice_id=notice,
            approver_ref=CLEAR_SEAT, reason="verified outage at courtyard")

        # Non-implicated seat gets 409 from 0106 trigger.
        r_clear = self.client.post(
            f"/api/console/notices/{notice}/instruction",
            json={"line": POISON_LINE})
        self.assertEqual(r_clear.status_code, 409, r_clear.text)

        # Implicated seat gets flat 404, never 409.
        self._sign_in(IMPLICATED_SEAT)
        r_imp = self.client.post(
            f"/api/console/notices/{notice}/instruction",
            json={"line": POISON_LINE})
        self.assertEqual(r_imp.status_code, 404, r_imp.text)
        self.assertEqual(r_imp.json()["detail"], _FLAT_MISS_NOTICE)
        self.assertEqual(self._stored_instruction(notice), SAFE_LINE)

    def test_unrenderable_brace_on_elevated_draft_no_422_oracle_for_implicated_seat(self):
        _, notice = self._seed_notice(
            shield_levels=("elevated",),
            implicated_refs=[IMPLICATED_SEAT],
        )
        self._sign_in(CLEAR_SEAT)
        self.assertEqual(
            self.client.post(
                f"/api/console/notices/{notice}/instruction",
                json={"line": SAFE_LINE}).status_code,
            200)
        r_clear = self.client.post(
            f"/api/console/notices/{notice}/instruction",
            json={"line": BRACE_LINE})
        self.assertEqual(r_clear.status_code, 422, r_clear.text)
        self.assertEqual(self._stored_instruction(notice), SAFE_LINE)

        self._sign_in(IMPLICATED_SEAT)
        r_imp = self.client.post(
            f"/api/console/notices/{notice}/instruction",
            json={"line": BRACE_LINE})
        self.assertEqual(r_imp.status_code, 404, r_imp.text)
        self.assertEqual(r_imp.json()["detail"], _FLAT_MISS_NOTICE)
        self.assertEqual(self._stored_instruction(notice), SAFE_LINE)

    def test_live_pg_concurrent_implication_blocks_on_for_share_and_returns_404(self):
        card_id, notice = self._seed_notice(
            shield_levels=("elevated",),
            implicated_refs=None,
        )
        self._sign_in(CLEAR_SEAT)
        self.assertEqual(
            self.client.post(
                f"/api/console/notices/{notice}/instruction",
                json={"line": SAFE_LINE}).status_code,
            200)

        # Sign in as the soon-to-be-implicated seat and extract cookie for worker thread.
        self._sign_in(IMPLICATED_SEAT)
        cookies = dict(self.client.cookies)

        result: dict[str, object] = {}

        def _worker():
            c = TestClient(app)
            c.cookies.update(cookies)
            result["resp"] = c.post(
                f"/api/console/notices/{notice}/instruction",
                json={"line": POISON_LINE})

        # Hold an uncommitted UPDATE on spine.cards so the route's pre-check
        # sees implicated_refs = NULL (Read Committed), then blocks on
        # `SELECT ... FROM spine.cards ... FOR SHARE` until we commit.
        with psycopg.connect(db_util.DSN, autocommit=False) as lock_conn:
            with lock_conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, true)", (T1,))
                cur.execute(
                    "UPDATE spine.cards SET implicated_refs = ARRAY[%s] "
                    "WHERE tenant_id = %s AND card_id = %s",
                    (IMPLICATED_SEAT, T1, card_id))
            t = threading.Thread(target=_worker, daemon=True)
            t.start()
            # Wait until PostgreSQL shows the route waiting on our card lock.
            deadline = time.monotonic() + 5.0
            blocked = False
            while time.monotonic() < deadline and t.is_alive():
                with self.conn.cursor() as obs:
                    obs.execute(
                        "SELECT 1 FROM pg_stat_activity "
                        "WHERE wait_event_type = 'Lock' "
                        "AND query LIKE '%FOR SHARE%'")
                    if obs.fetchone() is not None:
                        blocked = True
                        break
                time.sleep(0.02)
            lock_conn.commit()
            t.join(timeout=10.0)

        self.assertTrue(blocked, "route did not block on spine.cards FOR SHARE")
        resp = result["resp"]
        self.assertEqual(resp.status_code, 404, resp.text)
        self.assertEqual(resp.json()["detail"], _FLAT_MISS_NOTICE)
        self.assertEqual(self._stored_instruction(notice), SAFE_LINE)


if __name__ == "__main__":
    unittest.main()
