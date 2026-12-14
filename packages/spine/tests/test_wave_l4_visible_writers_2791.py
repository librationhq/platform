"""Issue #2791 Part 1 — zero-DB red-first -> green witnesses for the five
non-damper human-act store writers.

Failure modes driven through the public store-writer entry points before any
database transaction or cursor opens:
  1. `notify/restore_reach.py::resolve_restore_reach_task` (`resolver_ref`, `reason`):
     - Refuses C0/C1/DEL control chars, Unicode line/paragraph separators,
       all nine 0109 bidi controls (`U+202A`-`U+202E`, `U+2066`-`U+2069`),
       and lone UTF-16 surrogates with `ValueError` pre-DB.
     - Refuses empty/blank/invisible-only values (including lone bidi marks
       `U+200E`/`U+200F`) preserving covenant refusal copy.
     - Refuses non-`str` values and `str` subclasses (`type(x) is not str`)
       with `ValueError` pre-DB.
     - Preserves `autocommit` and `TransactionStatus.IDLE` guards.
     - Never silently `.strip()`-mutates accepted `resolver_ref` or `reason`:
       values reach SQL UPDATE, `spine.event_staging`, and returned dict verbatim.
  2. `triage/release.py::confirm_handoff` (`actor_ref`, `reason`)
  3. `triage/release.py::record_contact_attempt` (`actor_ref`, `reason`)
  4. `paging.py::acknowledge_page` (`actor_ref`)
  5. `page_delivery.py::record_manual_fallback` (`actor_ref`, optional `reached_ref`)
     - Same 0107/0109 single-line validation pre-DB, covenant refusal copy
       preserved, verbatim sealing without silent `.strip()` mutation, and
       positive controls including bidi marks (`U+200E`) and visible-plus-ZWSP.
"""
from __future__ import annotations

import contextlib
import json
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

from psycopg.pq import TransactionStatus

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import page_delivery, paging  # noqa: E402
from packages.spine.notify import restore_reach  # noqa: E402
from packages.spine.triage import release as triage_release  # noqa: E402

TENANT = "00000000-0000-4000-8000-000000002791"
CARD_ID = "11111111-2222-4333-8444-555555552791"
NOTICE_ID = "22222222-3333-4444-8555-666666662791"
TASK_ID = "33333333-4444-4555-8666-777777772791"
PAGE_ID = "44444444-5555-4666-8777-888888882791"
SUBJECT_ID = "55555555-6666-4777-8888-999999992791"
ACTION_ID = "66666666-7777-4888-8999-aaaaaaaa2791"
FIXED_NOW = datetime(2026, 12, 14, 15, 0, tzinfo=timezone.utc)

VALID_ACTOR = "dean-rivera"
VALID_REASON = "reached the resident by phone at the hall desk"
VALID_REACHED_REF = "desk-2791"

#: Forbidden 0107/0109 clause (2) characters plus lone UTF-16 surrogates.
FORBIDDEN_SINGLE_LINE_CHARS: dict[str, str] = {
    "NUL": "\x00",
    "TAB": "\t",
    "LF": "\n",
    "CR": "\r",
    "ESC": "\x1b",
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
    "HIGH_SURROGATE": "\ud800",
    "LOW_SURROGATE": "\udfff",
}

#: Values with zero visible characters (0107 clause (1)).
INVISIBLE_ONLY: dict[str, str] = {
    "empty": "",
    "ascii_spaces": "   ",
    "zwsp": "\u200b",
    "zwj": "\u200d",
    "bom": "\ufeff",
    "ideographic_space": "\u3000",
    "soft_hyphen": "\u00ad",
    "lrm_alone": "\u200e",
    "rlm_alone": "\u200f",
    "mixed": "\ufeff\u200b\u200d\u3000\u200e",
}


class _StrSubclass(str):
    """Plain `str` subclass — must be refused by exact-`str` check."""


class _EvilIterStr(str):
    """`str` subclass lying in `__iter__` to smuggle blank content."""

    def __iter__(self):
        return iter("ok")


NON_STR_VALUES: dict[str, object] = {
    "none": None,
    "int": 42,
    "bytes": b"dean-rivera",
    "list": ["dean-rivera"],
    "str_subclass": _StrSubclass("dean-rivera"),
    "evil_iter_str": _EvilIterStr("   "),
}

NON_NONE_NON_STR_VALUES: dict[str, object] = {
    k: v for k, v in NON_STR_VALUES.items() if k != "none"
}


class _TouchForbiddingConn:
    """Fails the test if any DB transaction or cursor opens before validation."""

    def __init__(
        self,
        *,
        autocommit: bool = True,
        tx_status: TransactionStatus = TransactionStatus.IDLE,
    ):
        self.autocommit = autocommit
        self.info = SimpleNamespace(transaction_status=tx_status)

    def transaction(self):
        raise AssertionError("DB transaction opened before text validation")

    def cursor(self):
        raise AssertionError("DB cursor opened before text validation")


class _ScriptedCursor:
    """Minimal offline cursor capturing SQL + params and replaying fetchone."""

    def __init__(self, *, ones: list[object], rowcounts: list[int] | None = None):
        self._ones = list(ones)
        self._rowcounts = list(rowcounts) if rowcounts is not None else []
        self.calls: list[tuple[str, object]] = []
        self.rowcount = 1

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql, params=None):
        self.calls.append((sql, params))
        if self._rowcounts:
            self.rowcount = self._rowcounts.pop(0)
        else:
            self.rowcount = 1

    def fetchone(self):
        if not self._ones:
            return None
        return self._ones.pop(0)


class _ScriptedConn:
    """Minimal offline connection with autocommit=True and IDLE status."""

    def __init__(self, *, ones: list[object], rowcounts: list[int] | None = None):
        self.autocommit = True
        self.info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)
        self.cur = _ScriptedCursor(ones=ones, rowcounts=rowcounts)

    @contextlib.contextmanager
    def transaction(self):
        yield

    def cursor(self):
        return self.cur


class ResolveRestoreReachTaskVisibilityTest(unittest.TestCase):
    """`notify/restore_reach.py::resolve_restore_reach_task`."""

    def test_refuses_forbidden_chars_in_resolver_ref_and_reason_pre_db(self):
        conn = _TouchForbiddingConn()
        for label, ch in FORBIDDEN_SINGLE_LINE_CHARS.items():
            with self.subTest(field="resolver_ref", char=label):
                with self.assertRaisesRegex(ValueError, "resolver_ref"):
                    restore_reach.resolve_restore_reach_task(
                        conn, tenant_id=TENANT, task_id=TASK_ID,
                        resolver_ref=f"dean{ch}rivera", reason=VALID_REASON)
            with self.subTest(field="reason", char=label):
                with self.assertRaisesRegex(ValueError, "reason"):
                    restore_reach.resolve_restore_reach_task(
                        conn, tenant_id=TENANT, task_id=TASK_ID,
                        resolver_ref=VALID_ACTOR, reason=f"reached{ch}by phone")

    def test_refuses_invisible_only_preserving_covenant_copy_pre_db(self):
        conn = _TouchForbiddingConn()
        for label, val in INVISIBLE_ONLY.items():
            with self.subTest(field="resolver_ref", kind=label):
                with self.assertRaisesRegex(ValueError, "NAMED human"):
                    restore_reach.resolve_restore_reach_task(
                        conn, tenant_id=TENANT, task_id=TASK_ID,
                        resolver_ref=val, reason=VALID_REASON)
            with self.subTest(field="reason", kind=label):
                with self.assertRaisesRegex(ValueError, "closing the last inch"):
                    restore_reach.resolve_restore_reach_task(
                        conn, tenant_id=TENANT, task_id=TASK_ID,
                        resolver_ref=VALID_ACTOR, reason=val)

    def test_refuses_non_str_values_pre_db(self):
        conn = _TouchForbiddingConn()
        for label, val in NON_STR_VALUES.items():
            with self.subTest(field="resolver_ref", kind=label):
                with self.assertRaises(ValueError):
                    restore_reach.resolve_restore_reach_task(
                        conn, tenant_id=TENANT, task_id=TASK_ID,
                        resolver_ref=val, reason=VALID_REASON)
            with self.subTest(field="reason", kind=label):
                with self.assertRaises(ValueError):
                    restore_reach.resolve_restore_reach_task(
                        conn, tenant_id=TENANT, task_id=TASK_ID,
                        resolver_ref=VALID_ACTOR, reason=val)

    def test_autocommit_and_idle_guards_remain_intact(self):
        non_auto = _TouchForbiddingConn(autocommit=False)
        with self.assertRaisesRegex(ValueError, "AUTOCOMMIT"):
            restore_reach.resolve_restore_reach_task(
                non_auto, tenant_id=TENANT, task_id=TASK_ID,
                resolver_ref=VALID_ACTOR, reason=VALID_REASON)
        busy = _TouchForbiddingConn(
            autocommit=True, tx_status=TransactionStatus.INTRANS)
        with self.assertRaisesRegex(ValueError, "idle AUTOCOMMIT"):
            restore_reach.resolve_restore_reach_task(
                busy, tenant_id=TENANT, task_id=TASK_ID,
                resolver_ref=VALID_ACTOR, reason=VALID_REASON)

    def test_positive_control_preserves_verbatim_without_silent_strip(self):
        cases = (
            ("plain", VALID_ACTOR, VALID_REASON),
            ("leading_trailing_spaces", "  dean-rivera  ",
             "  reached at residence desk  "),
            ("visible_plus_zwsp", "dean\u200brivera",
             "reached\u200bat residence desk"),
            ("visible_plus_lrm_bidi_mark", "dean\u200erivera",
             "reached\u200eat residence desk"),
        )
        for label, actor, reason in cases:
            with self.subTest(case=label):
                conn = _ScriptedConn(ones=[
                    (uuid.UUID(NOTICE_ID),),  # FOR NO KEY UPDATE OF n
                    (uuid.UUID(NOTICE_ID), "member:hall-1", "sms_timeout",
                     True, FIXED_NOW),        # UPDATE RETURNING
                    (uuid.UUID(CARD_ID),),    # SELECT card_id
                ])
                with mock.patch.object(restore_reach, "assert_session_tenant"):
                    served = restore_reach.resolve_restore_reach_task(
                        conn, tenant_id=TENANT, task_id=TASK_ID,
                        resolver_ref=actor, reason=reason)
                update_sql, update_params = conn.cur.calls[2]
                self.assertIn("UPDATE spine.restore_reach_tasks", update_sql)
                self.assertEqual(update_params[0], actor)
                self.assertEqual(update_params[1], reason)
                stage_sql, stage_params = conn.cur.calls[4]
                self.assertIn("INSERT INTO spine.event_staging", stage_sql)
                payload = json.loads(stage_params[2])
                self.assertEqual(payload["resolved_by"], actor)
                self.assertEqual(payload["resolved_reason"], reason)
                self.assertEqual(payload["_actor"],
                                 {"type": "human", "ref": actor})
                self.assertEqual(served["resolved_by"], actor)


class ConfirmHandoffVisibilityTest(unittest.TestCase):
    """`triage/release.py::confirm_handoff`."""

    def test_refuses_forbidden_chars_in_actor_ref_and_reason_pre_db(self):
        conn = _TouchForbiddingConn()
        for label, ch in FORBIDDEN_SINGLE_LINE_CHARS.items():
            with self.subTest(field="actor_ref", char=label):
                with self.assertRaisesRegex(ValueError, "actor_ref"):
                    triage_release.confirm_handoff(
                        conn, tenant_id=TENANT, card_id=CARD_ID,
                        actor_ref=f"op{ch}reyes", reason=VALID_REASON)
            with self.subTest(field="reason", char=label):
                with self.assertRaisesRegex(ValueError, "reason"):
                    triage_release.confirm_handoff(
                        conn, tenant_id=TENANT, card_id=CARD_ID,
                        actor_ref=VALID_ACTOR, reason=f"confirmed{ch}ems")

    def test_refuses_invisible_only_preserving_covenant_copy_pre_db(self):
        conn = _TouchForbiddingConn()
        for label, val in INVISIBLE_ONLY.items():
            with self.subTest(field="actor_ref", kind=label):
                with self.assertRaisesRegex(ValueError,
                                            "nobody's acknowledgment"):
                    triage_release.confirm_handoff(
                        conn, tenant_id=TENANT, card_id=CARD_ID,
                        actor_ref=val, reason=VALID_REASON)
            with self.subTest(field="reason", kind=label):
                with self.assertRaisesRegex(
                        ValueError, "handoff confirmation carries its reason"):
                    triage_release.confirm_handoff(
                        conn, tenant_id=TENANT, card_id=CARD_ID,
                        actor_ref=VALID_ACTOR, reason=val)

    def test_refuses_non_str_values_pre_db(self):
        conn = _TouchForbiddingConn()
        for label, val in NON_STR_VALUES.items():
            with self.subTest(field="actor_ref", kind=label):
                with self.assertRaises(ValueError):
                    triage_release.confirm_handoff(
                        conn, tenant_id=TENANT, card_id=CARD_ID,
                        actor_ref=val, reason=VALID_REASON)
            with self.subTest(field="reason", kind=label):
                with self.assertRaises(ValueError):
                    triage_release.confirm_handoff(
                        conn, tenant_id=TENANT, card_id=CARD_ID,
                        actor_ref=VALID_ACTOR, reason=val)

    def test_positive_control_preserves_verbatim_without_silent_strip(self):
        cases = (
            ("plain", "op.reyes", "member confirmed with dispatch"),
            ("leading_trailing_spaces", "  op.reyes  ",
             "  member confirmed with dispatch  "),
            ("visible_plus_zwsp", "op.\u200breyes",
             "confirmed\u200bwith dispatch"),
            ("visible_plus_lrm_bidi_mark", "op.\u200ereyes",
             "confirmed\u200ewith dispatch"),
        )
        for label, actor, reason in cases:
            with self.subTest(case=label):
                conn = _ScriptedConn(ones=[], rowcounts=[1, 1])
                with mock.patch.object(triage_release, "assert_session_tenant"):
                    triage_release.confirm_handoff(
                        conn, tenant_id=TENANT, card_id=CARD_ID,
                        actor_ref=actor, reason=reason)
                stage_sql, stage_params = conn.cur.calls[1]
                self.assertIn("redirect.handoff_confirmed", stage_sql)
                payload = json.loads(stage_params[2])
                self.assertEqual(payload["by"], actor)
                self.assertEqual(payload["reason"], reason)
                self.assertEqual(payload["_actor"],
                                 {"type": "human", "ref": actor})


class RecordContactAttemptVisibilityTest(unittest.TestCase):
    """`triage/release.py::record_contact_attempt`."""

    def test_refuses_forbidden_chars_in_actor_ref_and_reason_pre_db(self):
        conn = _TouchForbiddingConn()
        for label, ch in FORBIDDEN_SINGLE_LINE_CHARS.items():
            with self.subTest(field="actor_ref", char=label):
                with self.assertRaisesRegex(ValueError, "actor_ref"):
                    triage_release.record_contact_attempt(
                        conn, tenant_id=TENANT, card_id=CARD_ID,
                        actor_ref=f"op{ch}reyes", reason=VALID_REASON)
            with self.subTest(field="reason", char=label):
                with self.assertRaisesRegex(ValueError, "reason"):
                    triage_release.record_contact_attempt(
                        conn, tenant_id=TENANT, card_id=CARD_ID,
                        actor_ref=VALID_ACTOR, reason=f"called{ch}twice")

    def test_refuses_invisible_only_preserving_covenant_copy_pre_db(self):
        conn = _TouchForbiddingConn()
        for label, val in INVISIBLE_ONLY.items():
            with self.subTest(field="actor_ref", kind=label):
                with self.assertRaisesRegex(ValueError, "nobody's attempt"):
                    triage_release.record_contact_attempt(
                        conn, tenant_id=TENANT, card_id=CARD_ID,
                        actor_ref=val, reason=VALID_REASON)
            with self.subTest(field="reason", kind=label):
                with self.assertRaises(ValueError) as ctx:
                    triage_release.record_contact_attempt(
                        conn, tenant_id=TENANT, card_id=CARD_ID,
                        actor_ref=VALID_ACTOR, reason=val)
                self.assertEqual(
                    str(ctx.exception), triage_release.ATTEMPT_WITHOUT_REASON)

    def test_refuses_non_str_values_pre_db(self):
        conn = _TouchForbiddingConn()
        for label, val in NON_STR_VALUES.items():
            with self.subTest(field="actor_ref", kind=label):
                with self.assertRaises(ValueError):
                    triage_release.record_contact_attempt(
                        conn, tenant_id=TENANT, card_id=CARD_ID,
                        actor_ref=val, reason=VALID_REASON)
            with self.subTest(field="reason", kind=label):
                with self.assertRaises(ValueError):
                    triage_release.record_contact_attempt(
                        conn, tenant_id=TENANT, card_id=CARD_ID,
                        actor_ref=VALID_ACTOR, reason=val)

    def test_positive_control_preserves_verbatim_without_silent_strip(self):
        cases = (
            ("plain", VALID_ACTOR, "called callback number twice"),
            ("leading_trailing_spaces", "  dean-rivera  ",
             "  called callback number twice  "),
            ("visible_plus_zwsp", "dean\u200brivera",
             "called\u200bcallback twice"),
            ("visible_plus_lrm_bidi_mark", "dean\u200erivera",
             "called\u200ecallback twice"),
        )
        for label, actor, reason in cases:
            with self.subTest(case=label):
                conn = _ScriptedConn(ones=[
                    ("engaged",),  # SELECT overlay FOR UPDATE
                    (True,),       # sms_only -> True
                ])
                with mock.patch.object(triage_release, "assert_session_tenant"):
                    triage_release.record_contact_attempt(
                        conn, tenant_id=TENANT, card_id=CARD_ID,
                        actor_ref=actor, reason=reason)
                stage_sql, stage_params = conn.cur.calls[-1]
                self.assertIn("redirect.contact_attempted", stage_sql)
                payload = json.loads(stage_params[2])
                self.assertEqual(payload["variant"], "human_recorded")
                self.assertEqual(payload["by"], actor)
                self.assertEqual(payload["reason"], reason)
                self.assertEqual(payload["_actor"],
                                 {"type": "human", "ref": actor})


class AcknowledgePageVisibilityTest(unittest.TestCase):
    """`paging.py::acknowledge_page`."""

    def test_refuses_forbidden_chars_in_actor_ref_pre_db(self):
        conn = _TouchForbiddingConn()
        for label, ch in FORBIDDEN_SINGLE_LINE_CHARS.items():
            with self.subTest(char=label):
                with self.assertRaisesRegex(ValueError, "actor_ref"):
                    paging.acknowledge_page(
                        conn, tenant_id=TENANT, page_id=PAGE_ID,
                        actor_ref=f"oncall{ch}desk")

    def test_refuses_invisible_only_preserving_covenant_copy_pre_db(self):
        conn = _TouchForbiddingConn()
        for label, val in INVISIBLE_ONLY.items():
            with self.subTest(kind=label):
                with self.assertRaisesRegex(ValueError, "anonymous gravity"):
                    paging.acknowledge_page(
                        conn, tenant_id=TENANT, page_id=PAGE_ID,
                        actor_ref=val)

    def test_refuses_non_str_values_pre_db(self):
        conn = _TouchForbiddingConn()
        for label, val in NON_STR_VALUES.items():
            with self.subTest(kind=label):
                with self.assertRaises(ValueError):
                    paging.acknowledge_page(
                        conn, tenant_id=TENANT, page_id=PAGE_ID,
                        actor_ref=val)

    def test_positive_control_preserves_verbatim_without_silent_strip(self):
        cases = (
            ("plain", VALID_ACTOR),
            ("leading_trailing_spaces", "  dean-rivera  "),
            ("visible_plus_zwsp", "dean\u200brivera"),
            ("visible_plus_lrm_bidi_mark", "dean\u200erivera"),
        )
        for label, actor in cases:
            with self.subTest(case=label):
                conn = _ScriptedConn(ones=[
                    (uuid.UUID(PAGE_ID), "escalation_task",
                     uuid.UUID(SUBJECT_ID), uuid.UUID(CARD_ID)),
                ])
                with mock.patch.object(paging, "assert_session_tenant"):
                    paging.acknowledge_page(
                        conn, tenant_id=TENANT, page_id=PAGE_ID,
                        actor_ref=actor)
                update_sql, update_params = conn.cur.calls[0]
                self.assertIn("UPDATE spine.pages", update_sql)
                self.assertEqual(update_params[0], actor)
                stage_sql, stage_params = conn.cur.calls[1]
                self.assertIn("spine.event_staging", stage_sql)
                payload = json.loads(stage_params[3])
                self.assertEqual(payload["_actor"],
                                 {"type": "human", "ref": actor})


class RecordManualFallbackVisibilityTest(unittest.TestCase):
    """`page_delivery.py::record_manual_fallback`."""

    def test_refuses_forbidden_chars_in_actor_ref_and_reached_ref_pre_db(self):
        conn = _TouchForbiddingConn()
        for label, ch in FORBIDDEN_SINGLE_LINE_CHARS.items():
            with self.subTest(field="actor_ref", char=label):
                with self.assertRaisesRegex(ValueError, "actor_ref"):
                    page_delivery.record_manual_fallback(
                        conn, tenant_id=TENANT, page_id=PAGE_ID,
                        actor_ref=f"dean{ch}rivera", outcome="attempted")
            with self.subTest(field="reached_ref", char=label):
                with self.assertRaisesRegex(ValueError, "reached_ref"):
                    page_delivery.record_manual_fallback(
                        conn, tenant_id=TENANT, page_id=PAGE_ID,
                        actor_ref=VALID_ACTOR, outcome="reached",
                        reached_ref=f"desk{ch}2791")

    def test_refuses_invisible_only_preserving_covenant_copy_pre_db(self):
        conn = _TouchForbiddingConn()
        for label, val in INVISIBLE_ONLY.items():
            with self.subTest(field="actor_ref", kind=label):
                with self.assertRaisesRegex(ValueError, "anonymous gravity"):
                    page_delivery.record_manual_fallback(
                        conn, tenant_id=TENANT, page_id=PAGE_ID,
                        actor_ref=val, outcome="attempted")
            with self.subTest(field="reached_ref", kind=label):
                with self.assertRaisesRegex(ValueError, "reached_ref"):
                    page_delivery.record_manual_fallback(
                        conn, tenant_id=TENANT, page_id=PAGE_ID,
                        actor_ref=VALID_ACTOR, outcome="reached",
                        reached_ref=val)

    def test_refuses_non_str_values_pre_db(self):
        conn = _TouchForbiddingConn()
        for label, val in NON_STR_VALUES.items():
            with self.subTest(field="actor_ref", kind=label):
                with self.assertRaises(ValueError):
                    page_delivery.record_manual_fallback(
                        conn, tenant_id=TENANT, page_id=PAGE_ID,
                        actor_ref=val, outcome="attempted")
        for label, val in NON_NONE_NON_STR_VALUES.items():
            with self.subTest(field="reached_ref", kind=label):
                with self.assertRaises(ValueError):
                    page_delivery.record_manual_fallback(
                        conn, tenant_id=TENANT, page_id=PAGE_ID,
                        actor_ref=VALID_ACTOR, outcome="reached",
                        reached_ref=val)

    def test_positive_control_preserves_verbatim_without_silent_strip(self):
        cases = (
            ("plain_attempted", VALID_ACTOR, "attempted", None),
            ("leading_trailing_spaces", "  dean-rivera  ", "attempted", None),
            ("visible_plus_zwsp", "dean\u200brivera", "attempted", None),
            ("visible_plus_lrm_bidi_mark", "dean\u200erivera",
             "attempted", None),
            ("reached_with_ref", VALID_ACTOR, "reached", VALID_REACHED_REF),
        )
        for label, actor, outcome, reached_ref in cases:
            with self.subTest(case=label):
                conn = _ScriptedConn(ones=[
                    (None, FIXED_NOW),                         # _lock_page
                    ("manual_required", True,
                     uuid.UUID(CARD_ID), False),               # SELECT phase
                    (uuid.UUID(ACTION_ID), uuid.UUID(PAGE_ID)),  # INSERT
                ])
                with mock.patch.object(page_delivery, "assert_session_tenant"):
                    page_delivery.record_manual_fallback(
                        conn, tenant_id=TENANT, page_id=PAGE_ID,
                        actor_ref=actor, outcome=outcome,
                        reached_ref=reached_ref)
                insert_sql, insert_params = conn.cur.calls[2]
                self.assertIn("INSERT INTO spine.page_manual_fallbacks",
                              insert_sql)
                self.assertEqual(insert_params[2], actor)
                self.assertEqual(insert_params[4], reached_ref)
                stage_sql, stage_params = conn.cur.calls[3]
                self.assertIn("INSERT INTO spine.event_staging", stage_sql)
                payload = json.loads(stage_params[3])
                self.assertEqual(payload["_actor"],
                                 {"type": "human", "ref": actor})
                if reached_ref is None:
                    self.assertNotIn("reached_ref", payload)
                else:
                    self.assertEqual(payload["reached_ref"], reached_ref)


if __name__ == "__main__":
    unittest.main()
