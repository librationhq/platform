"""Issues #2541 and #2543 — zero-DB offline witnesses (red-first -> green).

Failure modes driven through the public entry points before any DB write:
  #2541 (0107 clause (1) + 0109 clause (2) single-line control & bidi-override law):
    - `reasons.is_visible_single_line` / `reasons.require_visible_single_line`
      reject every C0 control (`\\x00`-`\\x1f`), DEL+C1 (`\\x7f`-`\\x9f`),
      LINE/PARAGRAPH SEPARATOR (`\\u2028`-`\\u2029`), and all nine Unicode bidi
      controls (`\\u202A`-`\\u202E`, `\\u2066`-`\\u2069`) even when embedded inside
      visible text, while still rejecting blank/invisible-only strings and still
      accepting lawful visible text (including bidi MARKS `\\u200E`/`\\u200F`/
      `\\u061C` and visible-plus-ZWSP without rewriting).
    - Existing `reasons.has_visible_character` remains intact for multi-line callers.
    - Every operator text parameter (`actor_ref`, `reason`, `owner_ref`,
      `approver_ref`, `authorized_by["operator_id"]`, `authorized_by["handle"]`,
      `harmed_recipients`) raises `ValueError` BEFORE touching the DB across:
        * `notify/correction.py::issue_correction`
        * `notify/correction.py::reopen_for_correction`
        * `notify/compose.py::compose_notice`
        * `notify/compose.py::record_approval`
        * `notify/lifecycle.py::_end_notice` and its public wrappers
          (`resolve_notice`, `expire_notice`, `withdraw_notice`,
          `reject_notice`, `withdraw_from_approved_notice`).

  #2543 (canonical lowercase hyphenated UUID sealing):
    - `lifecycle._end_notice` (and all public wrappers) returns canonical
      lowercase hyphenated `notice_id` (via `RETURNING notice_id`) and seals
      canonical `notice_id` into immutable `delivery.endpoint_suppressed` and
      `notice.resolved` / `notice.expired` / `notice.withdrawn` / `notice.rejected`
      events across UPPERCASE, 32-hex, and `{braced}` inputs.
    - `compose.record_approval` seals canonical lowercase hyphenated `notice_id`
      and `approval_id` into immutable `notice.approved` (ordinary and
      harm_correction) and canonical `snapshot_id` into `approvals.artifact`.
    - `compose.rendering_artifact` produces canonical `artifact["snapshot_id"]`
      and byte-identical `compose.artifact_hash(artifact)` across canonical,
      UPPERCASE, unhyphenated 32-hex, and `{braced}` UUID spellings.
"""
from __future__ import annotations

import contextlib
import json
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from types import MappingProxyType
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import reasons  # noqa: E402
from packages.spine.notify import compose as compose_mod  # noqa: E402
from packages.spine.notify import correction as correction_mod  # noqa: E402
from packages.spine.notify import lifecycle as lifecycle_mod  # noqa: E402
from packages.spine.statespec.model import Base  # noqa: E402
from packages.spine.notify.compose import (  # noqa: E402
    artifact_hash,
    compose_notice,
    record_approval,
    rendering_artifact,
)
from packages.spine.notify.correction import (  # noqa: E402
    correction_holds,
    issue_correction,
    reopen_for_correction,
)
from packages.spine.notify.lifecycle import (  # noqa: E402
    _end_notice,
    expire_notice,
    reject_notice,
    resolve_notice,
    withdraw_from_approved_notice,
    withdraw_notice,
)
from packages.spine.notify.templates import RATIFIED  # noqa: E402
from packages.spine.tests.staged_rows import staged_rows  # noqa: E402

T1 = "00000000-0000-4000-8000-000000002541"
CARD_ID = "11111111-2222-4333-8444-555555555555"
NOTICE_ID = "aa11bb22-cc33-4dd4-8ee5-ff66778899aa"
SNAP_ID = "bb22cc33-dd44-4ee5-8ff6-0011223344bb"
APPR_ID = "cc33dd44-ee55-4ff6-8007-1122334455cc"
EVENT_ID = "dd44ee55-ff66-4007-8118-2233445566dd"
OP_ID = "ee55ff66-0077-4118-8229-3344556677ee"
NOW = datetime(2026, 8, 14, 14, 0, tzinfo=timezone.utc)
EXPIRY = NOW + timedelta(days=2)

#: Exact 0109 clause (2) representatives required across all five entry points.
FORBIDDEN_CHARS: dict[str, str] = {
    "LF": "\n",
    "CR": "\r",
    "TAB": "\t",
    "NUL": "\x00",
    "US": "\x1f",
    "DEL": "\x7f",
    "C1_PAD": "\u0080",
    "NEL": "\u0085",
    "C1_APC": "\u009f",
    "LINE_SEP": "\u2028",
    "PARA_SEP": "\u2029",
    "LRE": "\u202a",
    "RLE": "\u202b",
    "PDF": "\u202c",
    "LRO": "\u202d",
    "RLO": "\u202e",
    "LRI": "\u2066",
    "RLI": "\u2067",
    "FSI": "\u2068",
    "PDI": "\u2069",
}


def _uuid_variants(canonical: str) -> dict[str, str]:
    return {
        "canonical": canonical,
        "uppercase": canonical.upper(),
        "hex32_lower": canonical.replace("-", ""),
        "hex32_upper": canonical.replace("-", "").upper(),
        "braced_lower": "{" + canonical + "}",
        "braced_upper": "{" + canonical.upper() + "}",
    }


def _pg_parse_uuid(value) -> uuid.UUID:
    """Emulate PostgreSQL uuid_in: accepts hyphenated, 32-hex, uppercase, braced."""
    if isinstance(value, uuid.UUID):
        return value
    return uuid.UUID(str(value).strip())


class _TouchForbiddingConn:
    """Fails the test if any DB cursor or transaction opens before validation."""

    def cursor(self):
        raise AssertionError("DB cursor opened before operator text validation")

    def transaction(self):
        raise AssertionError("DB transaction opened before operator text validation")


class _TenantOnlyForbiddingConn:
    """Permits ONLY session-tenant (`SELECT spine.current_tenant()`) and
    isolation (`SHOW transaction_isolation`) checks (#3231); forbids any table
    read or write before operator text / UUID validation."""

    def cursor(self):
        class _Cur:
            def __init__(self_c):
                self_c._one = None

            def __enter__(self_c):
                return self_c

            def __exit__(self_c, *_exc):
                return False

            def execute(self_c, sql, params=None):
                q = " ".join(str(sql).split())
                if q == "SELECT spine.current_tenant()":
                    self_c._one = (T1,)
                elif q == "SHOW transaction_isolation":
                    self_c._one = ("read committed",)
                else:
                    raise AssertionError(
                        f"DB table query/write executed before validation: {q}"
                    )

            def fetchone(self_c):
                return self_c._one

        return _Cur()

    @contextlib.contextmanager
    def transaction(self):
        yield


class _TenantOnlyConn:
    """Allows only `SELECT spine.current_tenant()` (#3236 pre-validation
    tenancy guard) and fails loud if any domain SQL runs before validation."""

    def cursor(self):
        class _Cur:
            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, sql: str, _params=None):
                if " ".join(sql.split()) != "SELECT spine.current_tenant()":
                    raise AssertionError(f"domain SQL opened before validation: {sql}")

            def fetchone(self):
                return (T1,)

        return _Cur()

    @contextlib.contextmanager
    def transaction(self):
        yield


class _LifecycleUuidStubCursor:
    def __init__(self, state: dict):
        self._s = state
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    @property
    def connection(self):
        return self._s["conn"]

    def execute(self, sql: str, params=None):
        q = " ".join(sql.split())
        self._rows = []
        self.rowcount = 0
        self._s["queries"].append((q, params))
        s = self._s
        notice_uuid = uuid.UUID(s["notice_id"])
        card_uuid = uuid.UUID(s["card_id"])
        appr_uuid = uuid.UUID(s["approval_id"]) if s["approval_id"] else None

        if q == "SELECT spine.current_tenant()":
            self._rows = [(s["tenant_id"],)]
        elif q == "SHOW transaction_isolation":
            self._rows = [("read committed",)]
        elif q == "LOCK TABLE spine.operator_roles IN SHARE MODE":
            pass
        elif q.startswith("SELECT o.active FROM spine.operators o"):
            self._rows = [(True,)]
        elif "shield_officer" in q and "FROM spine.operator_roles" in q:
            self._rows = [(False,)]
        elif q.startswith("SELECT r.zone FROM spine.operator_roles r"):
            self._rows = [(None,)]
        elif q.startswith("SELECT card_id, audience_idx, harm_correction FROM spine.notices"):
            if _pg_parse_uuid(params[1]) == notice_uuid:
                self._rows = [(card_uuid, 0, s["harm_correction"])]
        elif q.startswith("SELECT base, protect FROM spine.cards"):
            self._rows = [("active", "guiding")]
        elif q.startswith("SELECT card_id, audience_idx, harm_correction, state, approval_id FROM spine.notices"):
            if _pg_parse_uuid(params[1]) == notice_uuid:
                self._rows = [(card_uuid, 0, s["harm_correction"], s["state"], appr_uuid)]
        elif q.startswith("UPDATE spine.notices SET state = %s"):
            to_state, _tid, raw_nid, from_states = params[:4]
            if _pg_parse_uuid(raw_nid) == notice_uuid and s["state"] in from_states:
                s["state"] = to_state
                self.rowcount = 1
                if "RETURNING notice_id, card_id, approval_id, expiry" in q:
                    self._rows = [(notice_uuid, card_uuid, appr_uuid, s["expiry"])]
                elif "RETURNING card_id, approval_id, expiry" in q:
                    self._rows = [(card_uuid, appr_uuid, s["expiry"])]
                else:
                    raise AssertionError(f"unexpected RETURNING clause: {q}")
        elif q.startswith("UPDATE spine.notices SET approval_id = NULL"):
            if _pg_parse_uuid(params[1]) == notice_uuid:
                s["approval_id"] = None
                self.rowcount = 1
        elif q.startswith("SELECT count(*) FROM spine.delivery_projections"):
            self._rows = [(len(s["queued_rows"]),)]
        elif q.startswith("UPDATE spine.delivery_projections SET state = 'endpoint_suppressed'"):
            if _pg_parse_uuid(params[2]) == notice_uuid:
                self._rows = list(s["queued_rows"])
                self.rowcount = len(self._rows)
        elif q.startswith("UPDATE spine.audiences a SET status = 'served'"):
            self.rowcount = 1
        elif q.startswith("SELECT delivery_id::text FROM spine.delivery_projections"):
            self._rows = [(d,) for d in s["reached_deliveries"]]
        elif q.startswith("INSERT INTO spine.event_staging"):
            literal = q.split("'")[1] if "'" in q else params[2]
            rows = staged_rows(q, params)
            for row in rows:
                payload_raw = row[2] if "'" in q else row[3]
                s["staged"].append((literal, json.loads(payload_raw)))
            self.rowcount = len(rows)
        else:
            raise AssertionError(f"unexpected SQL in lifecycle stub: {q}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _LifecycleUuidStubConn:
    def __init__(self, state: dict):
        self.state = state
        self.state["conn"] = self

    def cursor(self):
        return _LifecycleUuidStubCursor(self.state)

    @contextlib.contextmanager
    def transaction(self):
        yield


class _ComposeUuidStubCursor:
    def __init__(self, state: dict):
        self._s = state
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql: str, params=None):
        q = " ".join(sql.split())
        self._rows = []
        self.rowcount = 0
        s = self._s
        notice_uuid = uuid.UUID(s["notice_id"])
        snap_uuid = uuid.UUID(s["snapshot_id"])
        card_uuid = uuid.UUID(s["card_id"])
        appr_uuid = uuid.UUID(s["new_approval_id"])

        if q == "SELECT spine.current_tenant()":
            self._rows = [(s["tenant_id"],)]
        elif q == "SHOW transaction_isolation":
            self._rows = [("read committed",)]
        elif q == "LOCK TABLE spine.operator_roles IN SHARE MODE":
            pass
        elif q.startswith("SELECT o.active FROM spine.operators o"):
            self._rows = [(True,)]
        elif "shield_officer" in q and "FROM spine.operator_roles" in q:
            self._rows = [(False,)]
        elif q.startswith("SELECT r.zone FROM spine.operator_roles r"):
            self._rows = [(None,)]
        elif q.startswith("SELECT card_id, audience_idx, state, harm_correction, approval_id FROM spine.notices"):
            if _pg_parse_uuid(params[1]) == notice_uuid:
                self._rows = [(card_uuid, 0, s["state"], s["harm_correction"], None)]
        elif q.startswith("SELECT COALESCE((SELECT (p.value->>'frozen')"):
            self._rows = [(False, False)]
        elif q.startswith("SELECT snapshot_id, recipient_count FROM spine.impact_snapshots"):
            self._rows = [(snap_uuid, s["recipient_count"])]
        elif q.startswith("SELECT recipient_count, inclusion_traces, criteria_version FROM spine.impact_snapshots"):
            if _pg_parse_uuid(params[1]) == snap_uuid:
                self._rows = [(s["recipient_count"], s["traces"], "criteria/v1")]
        elif q.startswith("SELECT template_release, template_id, template_slots, instruction FROM spine.notices"):
            if _pg_parse_uuid(params[1]) == notice_uuid:
                self._rows = [(
                    "notice-templates/v2",
                    "ordinary.urgent",
                    {"place": "Cadwell Commons"},
                    "Use the east exit.",
                )]
        elif q.startswith("SELECT n.template_release, n.template_id, n.template_slots,"):
            if _pg_parse_uuid(params[1]) == notice_uuid:
                self._rows = [(
                    "notice-templates/v2",
                    "ordinary.urgent",
                    {"place": "Cadwell Commons"},
                    "Use the east exit.",
                    "Alert for {place}: {instruction}follow posted guidance.",
                    RATIFIED,
                )]
        elif q.startswith("SELECT card_id, audience_idx, harm_correction FROM spine.notices"):
            if _pg_parse_uuid(params[1]) == notice_uuid:
                self._rows = [(card_uuid, 0, s["harm_correction"])]
        elif q.startswith("SELECT base, protect FROM spine.cards"):
            self._rows = [("active", "impact_estimated")]
        elif q.startswith("SELECT card_id, audience_idx, harm_correction, state, approval_id FROM spine.notices"):
            if _pg_parse_uuid(params[1]) == notice_uuid:
                self._rows = [(card_uuid, 0, s["harm_correction"], s["state"], None)]
        elif q.startswith("SELECT status FROM spine.audiences"):
            self._rows = [("unserved",)]
        elif q.startswith("SELECT criteria_version, graph_release_ref, memberships_digest, threshold_versions::text FROM spine.impact_snapshots"):
            if _pg_parse_uuid(params[1]) == snap_uuid:
                self._rows = [("criteria/v1", "graph/v1", b"\x11" * 32, "{}")]
        elif q.startswith("INSERT INTO spine.approvals"):
            s["inserted_artifacts"].append(json.loads(params[5]))
            self._rows = [(appr_uuid,)]
            self.rowcount = 1
        elif q.startswith("UPDATE spine.notices SET state = 'approved'"):
            if _pg_parse_uuid(params[2]) == notice_uuid:
                self.rowcount = 1
                if "RETURNING notice_id" in q:
                    self._rows = [(notice_uuid,)]
        elif q.startswith("INSERT INTO spine.event_staging"):
            s["staged"].append(json.loads(params[2]))
            self.rowcount = 1
        elif q.startswith("INSERT INTO spine.harm_risk_episodes"):
            self.rowcount = 1  # the clock of an urgent approval (`waiting_alarm.watch`)
        else:
            raise AssertionError(f"unexpected SQL in compose stub: {q}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _ComposeUuidStubConn:
    def __init__(self, state: dict):
        self.state = state

    def cursor(self):
        return _ComposeUuidStubCursor(self.state)

    @contextlib.contextmanager
    def transaction(self):
        yield


class Issue2541SingleLineControlsTest(unittest.TestCase):
    """#2541: 0107 clause (1) + 0109 clause (2) across reasons & notify."""

    def test_reasons_single_line_predicate_matches_0109_exact_ranges(self):
        self.assertTrue(
            hasattr(reasons, "is_visible_single_line"),
            "packages/spine/reasons.py must expose is_visible_single_line",
        )
        self.assertTrue(
            hasattr(reasons, "require_visible_single_line"),
            "packages/spine/reasons.py must expose require_visible_single_line",
        )
        pred = reasons.is_visible_single_line

        # Every single code point in 0109 clause (2) must be refused inside visible text.
        forbidden_codepoints = (
            list(range(0x00, 0x20))
            + list(range(0x7F, 0xA0))
            + [0x2028, 0x2029]
            + list(range(0x202A, 0x202F))
            + list(range(0x2066, 0x206A))
        )
        for cp in forbidden_codepoints:
            with self.subTest(codepoint=f"U+{cp:04X}"):
                self.assertFalse(pred(f"confirmed{chr(cp)}ok"))

        # Blank / invisible-only / None are refused (0107 clause (1)).
        for blank in (None, "", "   ", "\u200b", "\u200d", "\ufeff", "\u3000"):
            with self.subTest(blank=repr(blank)):
                self.assertFalse(pred(blank))

        # Lawful visible lines pass unchanged — including bidi MARKS (0109)
        # and visible-plus-ZWSP (0107: accept, never silently rewrite).
        for lawful in (
            "the pump repair is confirmed",
            "repair done\u200b",
            "hall A\u200e cleared",
            "hall B\u200f cleared",
            "hall C\u061c cleared",
            "hall\u00a0D cleared",
        ):
            with self.subTest(lawful=repr(lawful)):
                self.assertTrue(pred(lawful))
                self.assertEqual(
                    reasons.require_visible_single_line(
                        lawful, empty_message="blank", field="reason"
                    ),
                    lawful,
                )

        # Existing has_visible_character stays intact for multi-line callers.
        self.assertTrue(reasons.has_visible_character("line one\nline two"))

    def test_lone_utf16_surrogates_are_refused_before_db_across_all_entry_points(self):
        compose_conn = _TenantOnlyForbiddingConn()
        tconn = _TenantOnlyConn()
        pred = reasons.is_visible_single_line
        for cp in (0xD800, 0xD83D, 0xDBFF, 0xDC00, 0xDE00, 0xDFFF):
            surrogate_text = f"confirmed{chr(cp)}line"
            with self.subTest(codepoint=f"U+{cp:04X}"):
                self.assertFalse(pred(surrogate_text))
                with self.assertRaises(ValueError):
                    reasons.require_visible_single_line(
                        surrogate_text, empty_message="blank", field="reason"
                    )
                with self.assertRaises(ValueError):
                    compose_notice(
                        compose_conn,
                        tenant_id=T1,
                        card_id=CARD_ID,
                        audience_idx=0,
                        owner_ref=surrogate_text,
                        entities=["bldg-aspen"],
                    )
                with self.assertRaises(ValueError):
                    record_approval(
                        compose_conn,
                        tenant_id=T1,
                        notice_id=NOTICE_ID,
                        approver_ref=surrogate_text,
                        reason="verified building scope",
                    )
                with self.assertRaises(ValueError):
                    record_approval(
                        compose_conn,
                        tenant_id=T1,
                        notice_id=NOTICE_ID,
                        approver_ref="dean-rivera",
                        reason=surrogate_text,
                    )
                with self.assertRaises(ValueError):
                    issue_correction(
                        tconn,
                        tenant_id=T1,
                        card_id=CARD_ID,
                        corrects_event_id=EVENT_ID,
                        reason=surrogate_text,
                        actor_ref="dean-rivera",
                    )
                with self.assertRaises(ValueError):
                    reopen_for_correction(
                        tconn,
                        tenant_id=T1,
                        card_id=CARD_ID,
                        actor_ref="dean-rivera",
                        reason=surrogate_text,
                    )
                with self.assertRaises(ValueError):
                    resolve_notice(
                        tconn,
                        tenant_id=T1,
                        notice_id=NOTICE_ID,
                        actor_ref="ops-lead",
                        reason=surrogate_text,
                    )
        # Positive control: lawful supplementary-plane Unicode scalar passes.
        self.assertTrue(pred("alert \U0001f6a8 cleared"))

    def test_issue_correction_refuses_controls_and_bidi_before_db(self):
        conn = _TenantOnlyConn()
        for name, ch in FORBIDDEN_CHARS.items():
            dirty = f"ops{ch}text"
            with self.subTest(field="actor_ref", char=name):
                with self.assertRaises(ValueError):
                    issue_correction(
                        conn,
                        tenant_id=T1,
                        card_id=CARD_ID,
                        corrects_event_id=EVENT_ID,
                        reason="wrong stair named",
                        actor_ref=dirty,
                    )
            with self.subTest(field="reason", char=name):
                with self.assertRaises(ValueError):
                    issue_correction(
                        conn,
                        tenant_id=T1,
                        card_id=CARD_ID,
                        corrects_event_id=EVENT_ID,
                        reason=dirty,
                        actor_ref="dean-rivera",
                    )
            with self.subTest(field="harmed_recipients", char=name):
                with self.assertRaises(ValueError):
                    issue_correction(
                        conn,
                        tenant_id=T1,
                        card_id=CARD_ID,
                        corrects_event_id=EVENT_ID,
                        reason="wrong stair named",
                        actor_ref="dean-rivera",
                        harmed_recipients=[dirty],
                    )

    def test_issue_correction_refuses_bare_str_bytes_and_non_iterable_harmed_recipients(self):
        conn = _TenantOnlyConn()
        for bad in (
            "m-2543-01",
            "",
            "   ",
            b"m-2543-01",
            bytearray(b"m-2543-01"),
            42,
            True,
            {"member_ref": "m-harmed-01", "note": "x"},
            {},
            MappingProxyType({"member_ref": "m-harmed-01"}),
            MappingProxyType({}),
        ):
            with self.subTest(harmed_recipients=repr(bad)):
                with self.assertRaises(ValueError):
                    issue_correction(
                        conn,
                        tenant_id=T1,
                        card_id=CARD_ID,
                        corrects_event_id=EVENT_ID,
                        reason="wrong stair named",
                        actor_ref="dean-rivera",
                        harmed_recipients=bad,
                    )

    def test_reopen_for_correction_refuses_controls_and_bidi_before_db(self):
        conn = _TenantOnlyConn()
        for name, ch in FORBIDDEN_CHARS.items():
            dirty = f"ops{ch}text"
            with self.subTest(field="actor_ref", char=name):
                with self.assertRaises(ValueError):
                    reopen_for_correction(
                        conn,
                        tenant_id=T1,
                        card_id=CARD_ID,
                        actor_ref=dirty,
                        reason="reopening for harm confession",
                    )
            with self.subTest(field="reason", char=name):
                with self.assertRaises(ValueError):
                    reopen_for_correction(
                        conn,
                        tenant_id=T1,
                        card_id=CARD_ID,
                        actor_ref="dean-rivera",
                        reason=dirty,
                    )

    def test_compose_notice_refuses_controls_and_bidi_in_owner_ref_before_db(self):
        conn = _TenantOnlyForbiddingConn()
        for name, ch in FORBIDDEN_CHARS.items():
            dirty = f"ops-lead{ch}extra"
            with self.subTest(field="owner_ref", char=name):
                with self.assertRaises(ValueError):
                    compose_notice(
                        conn,
                        tenant_id=T1,
                        card_id=CARD_ID,
                        audience_idx=0,
                        owner_ref=dirty,
                        entities=["bldg-aspen"],
                    )

    def test_record_approval_refuses_controls_and_bidi_before_db(self):
        conn = _TenantOnlyForbiddingConn()
        for name, ch in FORBIDDEN_CHARS.items():
            dirty = f"dean{ch}rivera"
            with self.subTest(field="approver_ref", char=name):
                with self.assertRaises(ValueError):
                    record_approval(
                        conn,
                        tenant_id=T1,
                        notice_id=NOTICE_ID,
                        approver_ref=dirty,
                        reason="verified building scope",
                    )
            with self.subTest(field="reason", char=name):
                with self.assertRaises(ValueError):
                    record_approval(
                        conn,
                        tenant_id=T1,
                        notice_id=NOTICE_ID,
                        approver_ref="dean-rivera",
                        reason=dirty,
                    )
            with self.subTest(field="authorized_by.operator_id", char=name):
                with self.assertRaises(ValueError):
                    record_approval(
                        conn,
                        tenant_id=T1,
                        notice_id=NOTICE_ID,
                        approver_ref="dean-rivera",
                        reason="verified building scope",
                        authorized_by={"operator_id": dirty, "handle": "ops-lead"},
                        expiry=EXPIRY,
                    )
            with self.subTest(field="authorized_by.handle", char=name):
                with self.assertRaises(ValueError):
                    record_approval(
                        conn,
                        tenant_id=T1,
                        notice_id=NOTICE_ID,
                        approver_ref="dean-rivera",
                        reason="verified building scope",
                        authorized_by={"operator_id": OP_ID, "handle": dirty},
                        expiry=EXPIRY,
                    )

    def test_lifecycle_end_notice_and_wrappers_refuse_controls_and_bidi_before_db(self):
        conn = _TenantOnlyConn()
        wrappers = (
            ("resolve_notice", resolve_notice),
            ("expire_notice", expire_notice),
            ("withdraw_notice", withdraw_notice),
            ("reject_notice", reject_notice),
            ("withdraw_from_approved_notice", withdraw_from_approved_notice),
        )
        for name, ch in FORBIDDEN_CHARS.items():
            dirty = f"ops{ch}lead"
            for wname, fn in wrappers:
                with self.subTest(wrapper=wname, field="actor_ref", char=name):
                    with self.assertRaises(ValueError):
                        fn(
                            conn,
                            tenant_id=T1,
                            notice_id=NOTICE_ID,
                            actor_ref=dirty,
                            reason="incident cleared",
                        )
                with self.subTest(wrapper=wname, field="reason", char=name):
                    with self.assertRaises(ValueError):
                        fn(
                            conn,
                            tenant_id=T1,
                            notice_id=NOTICE_ID,
                            actor_ref="ops-lead",
                            reason=dirty,
                        )
            with self.subTest(wrapper="_end_notice", field="reason", char=name):
                with self.assertRaises(ValueError):
                    _end_notice(
                        conn,
                        tenant_id=T1,
                        notice_id=NOTICE_ID,
                        actor_ref="ops-lead",
                        reason=dirty,
                        act="dispatch_expire",
                    )


class Issue2543CanonicalUuidSealingTest(unittest.TestCase):
    """#2543: canonical lowercase hyphenated UUID sealing across lifecycle & compose."""

    def test_resolve_notice_seals_and_returns_canonical_notice_id_across_variants(self):
        for variant_name, raw_nid in _uuid_variants(NOTICE_ID).items():
            with self.subTest(variant=variant_name):
                state = {
                    "tenant_id": T1,
                    "notice_id": NOTICE_ID,
                    "card_id": CARD_ID,
                    "approval_id": APPR_ID,
                    "state": "notice_active",
                    "harm_correction": True,
                    "expiry": EXPIRY,
                    "queued_rows": [("m-2543-01", "sms")],
                    "reached_deliveries": [],
                    "staged": [],
                    "queries": [],
                }
                conn = _LifecycleUuidStubConn(state)
                with mock.patch.object(lifecycle_mod, "complete_protect", return_value=False):
                    out = resolve_notice(
                        conn,
                        tenant_id=T1,
                        notice_id=raw_nid,
                        actor_ref="ops-lead",
                        reason="water restored",
                    )
                self.assertEqual(out["notice_id"], NOTICE_ID)
                self.assertEqual(out["state"], "notice_resolved")
                self.assertEqual(out["held_rows_withdrawn"], 1)
                self.assertEqual(len(state["staged"]), 2)
                suppressed_lit, suppressed_payload = state["staged"][0]
                resolved_lit, resolved_payload = state["staged"][1]
                self.assertEqual(suppressed_lit, "delivery.endpoint_suppressed")
                self.assertEqual(suppressed_payload["notice_id"], NOTICE_ID)
                self.assertEqual(resolved_lit, "notice.resolved")
                self.assertEqual(resolved_payload["notice_id"], NOTICE_ID)
                # Verify UPDATE RETURNING explicitly requests notice_id from PG.
                update_sqls = [
                    q for q, _ in state["queries"] if q.startswith("UPDATE spine.notices SET state = %s")
                ]
                self.assertEqual(len(update_sqls), 1)
                self.assertIn("RETURNING notice_id", update_sqls[0])

    def test_end_notice_all_acts_seal_canonical_notice_id_and_approval_id(self):
        cases = (
            ("expire", "notice_active", "notice.expired", False),
            ("dispatch_expire", "dispatching", "notice.expired", True),
            ("withdraw", "draft", "notice.withdrawn", False),
            ("reject", "pending_approval", "notice.rejected", False),
            ("withdraw_approved", "approved", "notice.withdrawn", False),
        )
        for act, start_state, expected_literal, require_due in cases:
            for variant_name in ("uppercase", "hex32_lower", "braced_upper"):
                raw_nid = _uuid_variants(NOTICE_ID)[variant_name]
                with self.subTest(act=act, variant=variant_name):
                    state = {
                        "tenant_id": T1,
                        "notice_id": NOTICE_ID,
                        "card_id": CARD_ID,
                        "approval_id": APPR_ID,
                        "state": start_state,
                        "harm_correction": False,
                        "expiry": EXPIRY,
                        "queued_rows": [],
                        "reached_deliveries": ["99999999-8888-4777-8666-555555555555"],
                        "staged": [],
                        "queries": [],
                    }
                    conn = _LifecycleUuidStubConn(state)
                    with mock.patch.object(lifecycle_mod, "complete_protect", return_value=False):
                        out = _end_notice(
                            conn,
                            tenant_id=T1,
                            notice_id=raw_nid,
                            actor_ref="ops-lead",
                            reason="ending verified",
                            act=act,
                            require_due=require_due,
                        )
                    self.assertEqual(out["notice_id"], NOTICE_ID)
                    if act == "withdraw_approved":
                        self.assertEqual(out["superseded_approval_id"], APPR_ID)
                    self.assertEqual(len(state["staged"]), 1)
                    lit, payload = state["staged"][0]
                    self.assertEqual(lit, expected_literal)
                    self.assertEqual(payload["notice_id"], NOTICE_ID)
                    if act == "withdraw_approved":
                        self.assertEqual(payload["superseded_approval_id"], APPR_ID)

    def test_record_approval_seals_canonical_notice_id_across_variants(self):
        for harm in (False, True):
            for variant_name, raw_nid in _uuid_variants(NOTICE_ID).items():
                with self.subTest(harm_correction=harm, variant=variant_name):
                    state = {
                        "tenant_id": T1,
                        "notice_id": NOTICE_ID,
                        "snapshot_id": SNAP_ID,
                        "card_id": CARD_ID,
                        "new_approval_id": APPR_ID,
                        "state": "draft",
                        "harm_correction": harm,
                        "recipient_count": 6,
                        "traces": [
                            {"reason_refs": [f"ref-{i:02d}"], "edge_types": ["residence"]}
                            for i in range(6)
                        ],
                        "inserted_artifacts": [],
                        "staged": [],
                    }
                    conn = _ComposeUuidStubConn(state)
                    extra = (
                        {
                            "authorized_by": {"operator_id": OP_ID, "handle": "ops-lead"},
                            "expiry": EXPIRY,
                        }
                        if harm
                        else {}
                    )
                    appr_id = record_approval(
                        conn,
                        tenant_id=T1,
                        notice_id=raw_nid,
                        approver_ref="dean-rivera",
                        reason="audience and wording verified",
                        **extra,
                    )
                    self.assertEqual(appr_id, APPR_ID)
                    self.assertEqual(len(state["staged"]), 1)
                    payload = state["staged"][0]
                    self.assertEqual(payload["notice_id"], NOTICE_ID)
                    self.assertEqual(payload["approval_id"], APPR_ID)
                    self.assertEqual(state["inserted_artifacts"][0]["snapshot_id"], SNAP_ID)

    def test_rendering_artifact_and_artifact_hash_invariant_across_uuid_spellings(self):
        state = {
            "tenant_id": T1,
            "notice_id": NOTICE_ID,
            "snapshot_id": SNAP_ID,
            "card_id": CARD_ID,
            "new_approval_id": APPR_ID,
            "state": "draft",
            "harm_correction": False,
            "recipient_count": 6,
            "traces": [
                {"reason_refs": [f"ref-{i:02d}"], "edge_types": ["residence"]}
                for i in range(6)
            ],
            "inserted_artifacts": [],
            "staged": [],
        }
        conn = _ComposeUuidStubConn(state)
        baseline = rendering_artifact(
            conn, tenant_id=T1, snapshot_id=SNAP_ID, notice_id=NOTICE_ID
        )
        baseline_hash = artifact_hash(baseline)
        self.assertEqual(baseline["snapshot_id"], SNAP_ID)

        for variant_name, raw_snap in _uuid_variants(SNAP_ID).items():
            raw_nid = _uuid_variants(NOTICE_ID)[variant_name]
            with self.subTest(variant=variant_name):
                art = rendering_artifact(
                    conn, tenant_id=T1, snapshot_id=raw_snap, notice_id=raw_nid
                )
                self.assertEqual(art["snapshot_id"], SNAP_ID)
                self.assertEqual(art, baseline)
                self.assertEqual(artifact_hash(art), baseline_hash)

    def test_issue_correction_seals_canonical_uuids_and_accepts_uuid_objects(self):
        class _CorrectionUuidStubCursor:
            def __init__(self, state: dict):
                self._s = state
                self._rows: list[tuple] = []

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, sql: str, params=None):
                q = " ".join(sql.split())
                self._rows = []
                s = self._s
                ev_u = uuid.UUID(s["event_id"])
                card_u = uuid.UUID(s["card_id"])
                nid_u = uuid.UUID(s["notice_id"])
                if q == "SELECT spine.current_tenant()":
                    self._rows = [(T1,)]
                elif q.startswith("SELECT event_id, card_id FROM spine.events"):
                    if _pg_parse_uuid(params[0]) == ev_u and _pg_parse_uuid(params[2]) == card_u:
                        self._rows = [(ev_u, card_u)]
                elif q.startswith("SELECT 1 FROM spine.events"):
                    if _pg_parse_uuid(params[0]) == ev_u and _pg_parse_uuid(params[2]) == card_u:
                        self._rows = [(1,)]
                elif q.startswith("SELECT notice_id FROM spine.notices"):
                    if _pg_parse_uuid(params[0]) == nid_u and _pg_parse_uuid(params[2]) == card_u:
                        self._rows = [(nid_u,)]
                elif q.startswith("SELECT 1 FROM spine.notices"):
                    if _pg_parse_uuid(params[0]) == nid_u and _pg_parse_uuid(params[2]) == card_u:
                        self._rows = [(1,)]
                elif q.startswith("SELECT 1 FROM spine.cards"):
                    if _pg_parse_uuid(params[1]) == card_u:
                        self._rows = [(1,)]
                elif q.startswith("INSERT INTO spine.event_staging"):
                    s["staged"].append((params[1], json.loads(params[2])))
                else:
                    raise AssertionError(f"unexpected SQL in correction stub: {q}")

            def fetchone(self):
                return self._rows[0] if self._rows else None

        class _CorrectionUuidStubConn:
            def __init__(self, state: dict):
                self.state = state

            def cursor(self):
                return _CorrectionUuidStubCursor(self.state)

            @contextlib.contextmanager
            def transaction(self):
                yield

        ev_variants = {
            **_uuid_variants(EVENT_ID),
            "uuid_obj": uuid.UUID(EVENT_ID),
        }
        nid_variants = {
            **_uuid_variants(NOTICE_ID),
            "uuid_obj": uuid.UUID(NOTICE_ID),
        }
        card_variants = {
            **_uuid_variants(CARD_ID),
            "uuid_obj": uuid.UUID(CARD_ID),
        }
        for vname in ev_variants:
            with self.subTest(variant=vname):
                state = {
                    "event_id": EVENT_ID,
                    "notice_id": NOTICE_ID,
                    "card_id": CARD_ID,
                    "staged": [],
                }
                conn = _CorrectionUuidStubConn(state)
                is_harm = issue_correction(
                    conn,
                    tenant_id=T1,
                    card_id=card_variants[vname],
                    corrects_event_id=ev_variants[vname],
                    reason="guidance misdirected resident",
                    actor_ref="dean-rivera",
                    harmed_recipients=["m-2543-01"],
                    corrects_notice_id=nid_variants[vname],
                )
                self.assertTrue(is_harm)
                self.assertEqual(len(state["staged"]), 1)
                staged_card, payload = state["staged"][0]
                self.assertEqual(staged_card, CARD_ID)
                self.assertEqual(payload["corrects_event_id"], EVENT_ID)
                self.assertEqual(payload["corrects_notice_id"], NOTICE_ID)

    def test_reopen_for_correction_returns_canonical_card_id_across_variants(self):
        class _ReopenStubConn:
            @contextlib.contextmanager
            def transaction(self):
                yield

            def cursor(self):
                class _Cur:
                    def __enter__(self):
                        return self

                    def __exit__(self, *_exc):
                        return False

                    def execute(self, sql, params=None):
                        pass

                    def fetchone(self):
                        return (T1,)

                return _Cur()

        fake_after = mock.Mock(
            base=Base.REOPENED_FOR_CORRECTION,
            prior_terminal=Base.RESOLVED,
        )
        variants = {**_uuid_variants(CARD_ID), "uuid_obj": uuid.UUID(CARD_ID)}
        for vname, raw_cid in variants.items():
            with self.subTest(variant=vname):
                with mock.patch.object(
                    correction_mod, "commit_action", return_value=fake_after
                ):
                    out = reopen_for_correction(
                        _ReopenStubConn(),
                        tenant_id=T1,
                        card_id=raw_cid,
                        actor_ref="dean-rivera",
                        reason="reopening for harm confession",
                    )
                self.assertEqual(out["card_id"], CARD_ID)

    def test_correction_holds_preserves_quarantine_holds_for_noncanonical_card_id(self):
        class _HoldsStubCursor:
            def __init__(self, canonical_cid: str):
                self._cid = canonical_cid
                self._rows: list[tuple] = []

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, sql: str, params=None):
                q = " ".join(sql.split())
                self._rows = []
                if q == "SELECT spine.current_tenant()":
                    self._rows = [(T1,)]
                elif q.startswith("SELECT 1 FROM spine.cards c"):
                    self._rows = []
                elif q.startswith("SELECT max(seq) FROM spine.events"):
                    self._rows = [(5,)]
                elif q.startswith("WITH back_to_triage AS ("):
                    # Exact PG JSONB text equality against canonical lowercase hyphenated card_id.
                    self._rows = [
                        ("reopen_meta", "reopened", 5, None, 0),
                        ("quarantined", None, 1 if params["card_id_text"] == self._cid else 0, None, 0),
                    ]
                else:
                    raise AssertionError(f"unexpected SQL in correction_holds stub: {q}")

            def fetchone(self):
                return self._rows[0] if self._rows else None

            def fetchall(self):
                return list(self._rows)

        class _HoldsStubConn:
            def __init__(self, canonical_cid: str):
                self._cid = canonical_cid

            def cursor(self):
                return _HoldsStubCursor(self._cid)

        variants = {**_uuid_variants(CARD_ID), "uuid_obj": uuid.UUID(CARD_ID)}
        for vname, raw_cid in variants.items():
            with self.subTest(variant=vname):
                since, holds = correction_holds(
                    _HoldsStubConn(CARD_ID), tenant_id=T1, card_id=raw_cid
                )
                self.assertEqual(since, [])
                self.assertEqual(
                    holds,
                    [{
                        "correction_event_id": None,
                        "notice_id": None,
                        "reason": "correction_unreadable",
                        "people": 0,
                    }],
                )

    def test_record_approval_canonicalizes_authorized_by_operator_id(self):
        for vname, raw_op_id in _uuid_variants(OP_ID).items():
            with self.subTest(operator_id_variant=vname):
                state = {
                    "tenant_id": T1,
                    "notice_id": NOTICE_ID,
                    "snapshot_id": SNAP_ID,
                    "card_id": CARD_ID,
                    "new_approval_id": APPR_ID,
                    "state": "draft",
                    "harm_correction": True,
                    "recipient_count": 6,
                    "traces": [
                        {"reason_refs": [f"ref-{i:02d}"], "edge_types": ["residence"]}
                        for i in range(6)
                    ],
                    "inserted_artifacts": [],
                    "staged": [],
                }
                record_approval(
                    _ComposeUuidStubConn(state),
                    tenant_id=T1,
                    notice_id=NOTICE_ID.upper(),
                    approver_ref="dean-rivera",
                    reason="confession audience verified",
                    authorized_by={"operator_id": raw_op_id, "handle": "ops-lead"},
                    expiry=EXPIRY,
                )
                self.assertEqual(
                    state["staged"][0]["authorized_by"],
                    {"operator_id": OP_ID, "handle": "ops-lead"},
                )

    def test_malformed_and_urn_uuids_are_refused_before_sql_across_entry_points(self):
        tconn = _TenantOnlyConn()
        compose_conn = _TenantOnlyForbiddingConn()
        bad_uuids = (
            "not-a-uuid",
            f"urn:uuid:{NOTICE_ID}",
            f"urn:uuid:{{{NOTICE_ID}}}",
            f"{NOTICE_ID}\n",
            "",
        )
        for bad in bad_uuids:
            with self.subTest(bad_uuid=repr(bad)):
                with self.assertRaises(ValueError):
                    issue_correction(
                        tconn,
                        tenant_id=T1,
                        card_id=bad,
                        corrects_event_id=EVENT_ID,
                        reason="valid reason",
                        actor_ref="dean-rivera",
                    )
                with self.assertRaises(ValueError):
                    issue_correction(
                        tconn,
                        tenant_id=T1,
                        card_id=CARD_ID,
                        corrects_event_id=bad,
                        reason="valid reason",
                        actor_ref="dean-rivera",
                    )
                with self.assertRaises(ValueError):
                    issue_correction(
                        tconn,
                        tenant_id=T1,
                        card_id=CARD_ID,
                        corrects_event_id=EVENT_ID,
                        reason="valid reason",
                        actor_ref="dean-rivera",
                        corrects_notice_id=bad,
                    )
                with self.assertRaises(ValueError):
                    reopen_for_correction(
                        tconn,
                        tenant_id=T1,
                        card_id=bad,
                        actor_ref="dean-rivera",
                        reason="valid reason",
                    )
                with self.assertRaises(ValueError):
                    correction_holds(tconn, tenant_id=T1, card_id=bad)
                with self.assertRaises(ValueError):
                    compose_notice(
                        compose_conn,
                        tenant_id=T1,
                        card_id=bad,
                        audience_idx=0,
                        owner_ref="ops-lead",
                        entities=["bldg-aspen"],
                    )
                with self.assertRaises(ValueError):
                    record_approval(
                        compose_conn,
                        tenant_id=T1,
                        notice_id=bad,
                        approver_ref="dean-rivera",
                        reason="valid reason",
                    )
                with self.assertRaises(ValueError):
                    record_approval(
                        compose_conn,
                        tenant_id=T1,
                        notice_id=NOTICE_ID,
                        approver_ref="dean-rivera",
                        reason="valid reason",
                        authorized_by={"operator_id": bad, "handle": "ops-lead"},
                        expiry=EXPIRY,
                    )
                with self.assertRaises(ValueError):
                    rendering_artifact(
                        compose_conn,
                        tenant_id=T1,
                        snapshot_id=bad,
                        notice_id=NOTICE_ID,
                    )
                with self.assertRaises(ValueError):
                    rendering_artifact(
                        compose_conn,
                        tenant_id=T1,
                        snapshot_id=SNAP_ID,
                        notice_id=bad,
                    )
                with self.assertRaises(ValueError):
                    resolve_notice(
                        tconn,
                        tenant_id=T1,
                        notice_id=bad,
                        actor_ref="ops-lead",
                        reason="valid reason",
                    )


if __name__ == "__main__":
    unittest.main()
