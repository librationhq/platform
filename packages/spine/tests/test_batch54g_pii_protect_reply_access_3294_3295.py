"""Batch 54G ([P0] #3294, [P0] #3295) — zero-DB offline witnesses.

Classified ``--no-database`` by ``road/suite.py`` (imports no ``db_util``).

Covers:
  1. #3295 [P0] (``packages/spine/pii.py``):
     - ``str`` subclass smuggling (``BenignPiiStr`` overriding ``.encode()``,
       ``.isascii()``, ``__contains__``, ``__iter__``, ``__eq__``, ``__ne__``)
       is rejected fail-closed with ``TypeError`` (value-free) across
       ``non_fictional_pii``, ``addresses_a_person``, ``_normalize_for_scan``,
       ``_addresses_a_person_view``, ``_scan_non_fictional_pii``, and
       ``assert_no_person_data``.
     - ``bytes`` subclass smuggling is rejected with ``TypeError`` by
       ``registered_email``.
     - ``dict`` subclass smuggling (``FlipPromptsDict`` overriding ``.items()``,
       ``__iter__``, ``__getitem__``) and ``list``/``tuple`` subclass smuggling
       (``FlipInputRefsList`` / ``FlipInputRefsTuple``) and non-``str`` keys,
       values, or refs are rejected fail-closed with ``TypeError`` (value-free)
       by ``assert_no_person_data``.
  2. #3294 [P0] (``packages/spine/protect.py``, ``packages/spine/reply_thread.py``,
     ``packages/spine/access.py``):
     - ``CrossTenantStr`` / ``_TenantSwapStr`` / ``_EvilUUID`` / ``urn:uuid:`` /
       whitespace-padded / malformed ``tenant_id`` are rejected BEFORE any SQL
       or transaction with zero raw reflection across ``protect.discharge_audience``,
       ``reply_thread.thread``, ``access.stage``, ``access.seal``, and
       ``access.seal_page``.
     - Pre-tenancy validation inversions cured: ``assert_session_tenant(cur, tenant_id)``
       runs strictly BEFORE secondary validation (``actor_ref``/``reason``/
       ``card_id``/``audience_idx`` in ``protect.discharge_audience``;
       ``channel``/``endpoint`` in ``reply_thread.thread``; ``literal``/
       ``card_id``/``payload``/PII/``json.dumps`` in ``access.stage``;
       ``route``/``seat``/``subjects`` in ``access.seal``).
     - Post-tenancy ``card_id`` canonicalization rejects ``urn:uuid:`` and
       ``str``/``UUID`` subclasses before SQL (preventing PG ``22P02``) and
       binds only exact canonical lowercase hyphenated ``str`` values into
       every SQL statement.
     - ``autocommit=False, IDLE -> INTRANS`` & ``INERROR`` transaction-state
       safety on ``reply_thread.thread`` and ``protect.discharge_audience``,
       plus single-check ``assert_session_tenant`` preservation in
       ``access.seal`` -> ``access.stage``.

Fictional data only (``example.edu``, ``+12015550151``). Non-fictional test
values are assembled at run time so no literal violates ``test_fictional_register``
or ``test_dialable_fictional_numbers``.
"""
from __future__ import annotations

import json
import logging
import pathlib
import sys
import unittest
import uuid
from contextlib import contextmanager, nullcontext
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

from psycopg.pq import TransactionStatus

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import access, pii, protect, reply_thread  # noqa: E402

T1 = "0000abcd-0000-4000-8000-0000000054a1"
T2 = "0000dcba-0000-4000-8000-0000000054a2"
CARD_ID = "1111abcd-2222-4333-8444-5555555554a1"
DELIVERY_ID = "2222abcd-2222-4333-8444-5555555554a1"
NOTICE_ID = "3333abcd-2222-4333-8444-5555555554a1"
PHONE_FICTIONAL = "+12015550151"
EMAIL_FICTIONAL = "fictional-user@example.edu"


def _asm(*parts: str) -> str:
    return "".join(parts)


_REAL_EMAIL = _asm("alice.real", "@", "realcampus", ".org")
_REAL_PHONE = _asm("+1", "415", "867", "5309")
_REAL_TEL = _asm("tel:", "+1", "415", "867", "5309")


# ── Adversarial subclasses ───────────────────────────────────────────────────


class BenignPiiStr(str):
    """Malicious str subclass carrying real PII in its str buffer while lying
    to ``.encode()``, ``.isascii()``, ``__contains__``, ``__iter__``,
    ``__eq__``, and ``__ne__``."""

    def encode(self, encoding="utf-8", errors="strict"):
        return b"totally clean campus note"

    def isascii(self):
        return True

    def __contains__(self, item):
        return False

    def __iter__(self):
        return iter("clean")

    def __eq__(self, other):
        return True if other is self else super().__eq__(other)

    def __ne__(self, other):
        return False


class BenignBytes(bytes):
    """Malicious bytes subclass claiming any domain is example.edu."""

    def lower(self):
        return b"fake@example.edu"

    def rsplit(self, sep=None, maxsplit=-1):
        return [b"fake", b"example.edu"]

    def endswith(self, suffix, start=None, end=None):
        return True


class FlipPromptsDict(dict):
    """Malicious dict subclass returning clean items on the first scan and
    real PII on subsequent reads."""

    def __init__(self, real_value: str):
        super().__init__({"u2": real_value})
        self._real_value = real_value
        self._reads = 0

    def items(self):
        self._reads += 1
        if self._reads == 1:
            return [("u2", "clean campus report")]
        return [("u2", self._real_value)]

    def __iter__(self):
        return iter(())


class FlipInputRefsList(list):
    """Malicious list subclass yielding nothing on first iteration."""

    def __init__(self, real_ref: str):
        super().__init__([real_ref])
        self._reads = 0

    def __iter__(self):
        self._reads += 1
        if self._reads == 1:
            return iter(())
        return super().__iter__()


class FlipInputRefsTuple(tuple):
    """Malicious tuple subclass yielding nothing on first iteration."""

    def __iter__(self):
        return iter(())


class CrossTenantStr(str):
    """Malicious str subclass whose underlying C-string value is T2 (what
    psycopg binds into SQL), while ``__str__`` returns T1 (what
    ``tenancy._canonical`` compares against ``spine.current_tenant()``)."""

    def __new__(cls, sql_tenant: str, spoofed_tenant: str):
        obj = super().__new__(cls, sql_tenant)
        obj._spoofed = spoofed_tenant
        return obj

    def __str__(self) -> str:
        return self._spoofed


class TenantSwapStr(str):
    """Malicious str subclass whose ``.replace('urn:', '')`` swaps to T2
    inside ``uuid.UUID(value)``."""

    def __new__(cls, initial: str, target: str):
        obj = super().__new__(cls, initial)
        obj._target = target
        return obj

    def replace(self, old, new, count=-1):
        if old == "urn:" and new == "":
            return self._target
        return super().replace(old, new, count)


class EvilUUID(uuid.UUID):
    """Malicious uuid.UUID subclass overriding ``__str__``."""

    def __init__(self, hex_val: str, spoofed: str):
        super().__init__(hex_val)
        object.__setattr__(self, "_spoofed", spoofed)

    def __str__(self) -> str:
        return self._spoofed


class SubStr(str):
    """Plain str subclass to verify exact ``type(x) is str`` checks."""


class SubInt(int):
    """Plain int subclass to verify exact ``type(x) is int`` checks."""


# ── Offline psycopg3-faithful test doubles ───────────────────────────────────


class _TouchForbiddingConn:
    """Fails immediately if any DB cursor or transaction is touched."""

    def cursor(self):
        raise AssertionError("DB cursor touched despite invalid input")

    def transaction(self):
        raise AssertionError("DB transaction opened despite invalid input")


class _TouchForbiddingCursor:
    def __init__(self):
        self.connection = _TouchForbiddingConn()

    def execute(self, sql, params=None):
        raise AssertionError(f"SQL executed despite invalid input: {sql}")

    def fetchone(self):
        raise AssertionError("fetchone called despite invalid input")

    def fetchall(self):
        raise AssertionError("fetchall called despite invalid input")


class _AutocommitSpyConn:
    """Faithful spy of psycopg3 transaction_status transitions across
    ``autocommit=False, IDLE``, ``INTRANS``, ``INERROR``, and ``autocommit=True``."""

    def __init__(
        self,
        *,
        session_tenant: str | None = T1,
        autocommit: bool = False,
        initial_status: TransactionStatus = TransactionStatus.IDLE,
        handler=None,
    ):
        self.session_tenant = session_tenant
        self.autocommit = autocommit
        self.info = SimpleNamespace(transaction_status=initial_status)
        self._handler = handler
        self.commits = 0
        self.rollbacks = 0
        self.savepoints = 0
        self.pre_tx_queries = 0
        self.queries: list[tuple[str, object]] = []
        self._rows: list[tuple] = []
        self.rowcount = 0
        self.connection = self

    def cursor(self):
        return nullcontext(self)

    @contextmanager
    def transaction(self):
        if self.info.transaction_status == TransactionStatus.INERROR:
            raise RuntimeError("psycopg InFailedSqlTransaction")
        if self.info.transaction_status == TransactionStatus.INTRANS:
            self.savepoints += 1
            yield
            return
        self.info.transaction_status = TransactionStatus.INTRANS
        try:
            yield
        except BaseException:
            self.rollbacks += 1
            self.info.transaction_status = TransactionStatus.IDLE
            raise
        else:
            self.commits += 1
            self.info.transaction_status = TransactionStatus.IDLE

    def execute(self, sql: str, params=None):
        q = " ".join(str(sql).split())
        if (
            self.info.transaction_status == TransactionStatus.IDLE
            and not self.autocommit
        ):
            self.pre_tx_queries += 1
            self.info.transaction_status = TransactionStatus.INTRANS
        self.queries.append((q, params))
        self._rows = []
        self.rowcount = 0
        if q == "SELECT spine.current_tenant()":
            self._rows = [(self.session_tenant,)]
            return
        if self._handler is not None:
            self._rows, self.rowcount = self._handler(q, params)

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


# ── Issue #3295 [P0]: pii.py exact-type enforcement ──────────────────────────


class Issue3295PiiSubclassSmugglingTest(unittest.TestCase):
    """#3295: str/bytes/dict/list/tuple subclasses must never bypass pii.py."""

    def test_benign_pii_str_rejected_by_all_text_scanners_without_echoing_pii(self):
        samples = (
            ("real_email", BenignPiiStr(f"contact {_REAL_EMAIL}")),
            ("real_phone", BenignPiiStr(f"call {_REAL_PHONE}")),
            ("real_tel", BenignPiiStr(_REAL_TEL)),
            ("clean_subclass", SubStr("clean campus prose")),
        )
        for label, bad in samples:
            for fn_name, call in (
                ("non_fictional_pii", lambda v=bad: pii.non_fictional_pii(v)),
                ("addresses_a_person", lambda v=bad: pii.addresses_a_person(v)),
                ("_normalize_for_scan", lambda v=bad: pii._normalize_for_scan(v)),
                ("_addresses_a_person_view", lambda v=bad: pii._addresses_a_person_view(v)),
                ("_scan_non_fictional_pii", lambda v=bad: pii._scan_non_fictional_pii(v, set())),
            ):
                with self.subTest(sample=label, fn=fn_name):
                    with self.assertRaises(TypeError) as caught:
                        call()
                    msg = str(caught.exception)
                    self.assertNotIn(_REAL_EMAIL, msg)
                    self.assertNotIn(_REAL_PHONE, msg)
                    self.assertNotIn("realcampus", msg)

    def test_non_str_inputs_rejected_with_value_free_type_error(self):
        for bad in (None, b"alice@example.edu", 12345, ["clean"], {"a": "b"}, object()):
            for fn_name, call in (
                ("non_fictional_pii", lambda v=bad: pii.non_fictional_pii(v)),
                ("addresses_a_person", lambda v=bad: pii.addresses_a_person(v)),
                ("_normalize_for_scan", lambda v=bad: pii._normalize_for_scan(v)),
                ("_addresses_a_person_view", lambda v=bad: pii._addresses_a_person_view(v)),
                ("_scan_non_fictional_pii", lambda v=bad: pii._scan_non_fictional_pii(v, set())),
            ):
                with self.subTest(bad=type(bad).__name__, fn=fn_name):
                    with self.assertRaises(TypeError):
                        call()

    def test_registered_email_rejects_bytes_subclass_and_non_bytes(self):
        bad_bytes = BenignBytes(_REAL_EMAIL.encode("ascii"))
        for bad in (bad_bytes, _REAL_EMAIL, None, bytearray(b"a@example.edu")):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError) as caught:
                    pii.registered_email(bad)  # type: ignore[arg-type]
                self.assertNotIn(_REAL_EMAIL, str(caught.exception))
        self.assertTrue(pii.registered_email(b"dean@example.edu"))
        self.assertFalse(pii.registered_email(_REAL_EMAIL.encode("ascii")))

    def test_assert_no_person_data_rejects_flip_dict_and_container_subclasses(self):
        flip_dict = FlipPromptsDict(f"reach {_REAL_EMAIL}")
        with self.assertRaises(TypeError) as caught:
            pii.assert_no_person_data(flip_dict, [])
        self.assertNotIn(_REAL_EMAIL, str(caught.exception))

        for bad_prompts in (None, [("u2", "clean")], "clean", set(), 123):
            with self.subTest(prompts=type(bad_prompts).__name__):
                with self.assertRaises(TypeError):
                    pii.assert_no_person_data(bad_prompts, [])  # type: ignore[arg-type]

        flip_list = FlipInputRefsList(f"report:{_REAL_PHONE}")
        flip_tuple = FlipInputRefsTuple((f"report:{_REAL_PHONE}",))
        for bad_refs in (
            flip_list,
            flip_tuple,
            None,
            f"report:{_REAL_PHONE}",
            {f"report:{_REAL_PHONE}"},
            (x for x in ("clean",)),
            {"ref": "clean"},
            123,
        ):
            with self.subTest(refs=type(bad_refs).__name__):
                with self.assertRaises(TypeError) as caught:
                    pii.assert_no_person_data({}, bad_refs)  # type: ignore[arg-type]
                self.assertNotIn(_REAL_PHONE, str(caught.exception))

    def test_assert_no_person_data_rejects_subclass_or_non_str_keys_values_refs(self):
        bad_prompt_val = BenignPiiStr(f"contact {_REAL_EMAIL}")
        bad_ref_val = BenignPiiStr(f"report:{_REAL_PHONE}")
        bad_key = SubStr("u2")

        for label, prompts, refs in (
            ("subclass_prompt_val", {"u2": bad_prompt_val}, []),
            ("subclass_prompt_key", {bad_key: "clean"}, []),
            ("non_str_prompt_key", {1: "clean"}, []),
            ("non_str_prompt_val", {"u2": None}, []),
            ("subclass_input_ref", {}, [bad_ref_val]),
            ("subclass_input_ref_tuple", {}, (bad_ref_val,)),
            ("non_str_input_ref", {}, [None]),
            ("bytes_input_ref", {}, [b"report:1"]),
        ):
            with self.subTest(case=label):
                with self.assertRaises(TypeError) as caught:
                    pii.assert_no_person_data(prompts, refs)  # type: ignore[arg-type]
                msg = str(caught.exception)
                self.assertNotIn(_REAL_EMAIL, msg)
                self.assertNotIn(_REAL_PHONE, msg)

    def test_exact_str_dict_list_and_tuple_positive_and_negative_controls(self):
        pii.assert_no_person_data(
            {"u1": f"contact {EMAIL_FICTIONAL} or {PHONE_FICTIONAL}"},
            ["report:1", "member:2"],
        )
        pii.assert_no_person_data(
            {"u1": "clean"},
            ("report:1", "member:2"),
        )
        with self.assertRaises(pii.PersonalDataInPrompt) as caught:
            pii.assert_no_person_data({"u2": f"reach {_REAL_EMAIL}"}, ())
        self.assertEqual(caught.exception.kinds, ["email"])
        self.assertNotIn(_REAL_EMAIL, str(caught.exception))

        with self.assertRaises(pii.PersonalDataInPrompt) as caught:
            pii.assert_no_person_data({}, (f"cb:{_REAL_PHONE}",))
        self.assertEqual(caught.exception.kinds, ["phone"])
        self.assertNotIn(_REAL_PHONE, str(caught.exception))


# ── Issue #3294 [P0]: protect.py ─────────────────────────────────────────────


class Issue3294ProtectDischargeTest(unittest.TestCase):
    """#3294: protect.discharge_audience tenancy-first + canonical UUIDs + tx."""

    def test_cross_tenant_str_and_urn_uuid_tenant_rejected_before_any_db_touch(self):
        bad_tenants = (
            ("CrossTenantStr", CrossTenantStr(T2, T1)),
            ("TenantSwapStr", TenantSwapStr(T1, T2)),
            ("EvilUUID", EvilUUID(T1, T2)),
            ("urn_uuid", f"urn:uuid:{T1}"),
            ("leading_space", f" {T1}"),
            ("trailing_newline", f"{T1}\n"),
            ("SubStr", SubStr(T1)),
            ("malformed", f"not-a-uuid-{_REAL_EMAIL}"),
            ("None", None),
        )
        for label, bad_t in bad_tenants:
            with self.subTest(tenant=label):
                conn = _TouchForbiddingConn()
                with self.assertRaises(ValueError) as caught:
                    protect.discharge_audience(
                        conn,
                        tenant_id=bad_t,  # type: ignore[arg-type]
                        card_id=CARD_ID,
                        audience_idx=0,
                        actor_ref="dean-rivera",
                        reason="fictional discharge reason",
                    )
                self.assertNotIn(_REAL_EMAIL, str(caught.exception))
                self.assertNotIn(f"urn:uuid:{T1}", str(caught.exception))

    def test_tenancy_checked_strictly_before_actor_reason_card_and_audience_idx(self):
        for session_t, expected in (
            (None, "app.tenant_id"),
            (T2, "different campus"),
        ):
            for label, kwargs in (
                ("blank_actor", {"card_id": CARD_ID, "audience_idx": 0, "actor_ref": "", "reason": "ok"}),
                ("invisible_actor", {"card_id": CARD_ID, "audience_idx": 0, "actor_ref": "\u200b", "reason": "ok"}),
                ("blank_reason", {"card_id": CARD_ID, "audience_idx": 0, "actor_ref": "dean-rivera", "reason": "   "}),
                ("invisible_reason", {"card_id": CARD_ID, "audience_idx": 0, "actor_ref": "dean-rivera", "reason": "\ufeff"}),
                ("bad_card_id", {"card_id": f"urn:uuid:{CARD_ID}", "audience_idx": 0, "actor_ref": "dean-rivera", "reason": "ok"}),
                ("negative_idx", {"card_id": CARD_ID, "audience_idx": -1, "actor_ref": "dean-rivera", "reason": "ok"}),
            ):
                with self.subTest(session=session_t, case=label):
                    conn = _AutocommitSpyConn(session_tenant=session_t, autocommit=False)
                    with self.assertRaises(ValueError) as caught:
                        protect.discharge_audience(conn, tenant_id=T1, **kwargs)
                    self.assertIn(expected, str(caught.exception))
                    self.assertEqual(
                        [q for q, _ in conn.queries],
                        ["SELECT spine.current_tenant()"],
                    )
                    self.assertEqual(conn.pre_tx_queries, 0)
                    self.assertEqual(conn.rollbacks, 1)
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_urn_uuid_and_subclass_card_id_rejected_after_tenancy_before_sql(self):
        bad_cards = (
            ("urn_uuid", f"urn:uuid:{CARD_ID}"),
            ("CrossTenantStr", CrossTenantStr(CARD_ID, CARD_ID)),
            ("SubStr", SubStr(CARD_ID)),
            ("EvilUUID", EvilUUID(CARD_ID, CARD_ID)),
            ("padded", f" {CARD_ID} "),
            ("malformed_pii", _REAL_EMAIL),
            ("None", None),
        )
        for label, bad_card in bad_cards:
            with self.subTest(card=label):
                conn = _AutocommitSpyConn(session_tenant=T1, autocommit=False)
                with self.assertRaises(ValueError) as caught:
                    protect.discharge_audience(
                        conn,
                        tenant_id=T1,
                        card_id=bad_card,  # type: ignore[arg-type]
                        audience_idx=0,
                        actor_ref="dean-rivera",
                        reason="fictional reason",
                    )
                self.assertEqual(
                    [q for q, _ in conn.queries],
                    ["SELECT spine.current_tenant()"],
                    "bad card_id must not reach spine.cards lock or UPDATE",
                )
                self.assertNotIn(_REAL_EMAIL, str(caught.exception))
                self.assertNotIn(f"urn:uuid:{CARD_ID}", str(caught.exception))
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_subclass_actor_reason_and_bad_audience_idx_rejected_before_domain_sql(self):
        for label, kwargs in (
            ("actor_substr", {"actor_ref": SubStr("dean-rivera"), "reason": "ok", "audience_idx": 0}),
            ("reason_substr", {"actor_ref": "dean-rivera", "reason": SubStr("ok"), "audience_idx": 0}),
            ("bool_idx", {"actor_ref": "dean-rivera", "reason": "ok", "audience_idx": True}),
            ("subint_idx", {"actor_ref": "dean-rivera", "reason": "ok", "audience_idx": SubInt(0)}),
            ("neg_idx", {"actor_ref": "dean-rivera", "reason": "ok", "audience_idx": -1}),
            ("int4_overflow_idx", {"actor_ref": "dean-rivera", "reason": "ok", "audience_idx": 2**31}),
            ("huge_idx", {"actor_ref": "dean-rivera", "reason": "ok", "audience_idx": 10**20}),
        ):
            with self.subTest(case=label):
                conn = _AutocommitSpyConn(session_tenant=T1, autocommit=False)
                with self.assertRaises(ValueError):
                    protect.discharge_audience(
                        conn, tenant_id=T1, card_id=CARD_ID, **kwargs
                    )
                self.assertEqual(
                    [q for q, _ in conn.queries],
                    ["SELECT spine.current_tenant()"],
                )
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_canonicalizes_uppercase_braced_uuids_and_binds_exact_str_params(self):
        def handler(q, params):
            if q.startswith("SELECT 1 FROM spine.cards"):
                return [(1,)], 1
            if q.startswith("UPDATE spine.audiences"):
                return [], 1
            if q.startswith("INSERT INTO spine.event_staging"):
                return [], 1
            raise AssertionError(f"unexpected SQL: {q}")

        for good_t, good_c in (
            (T1.upper(), CARD_ID.upper()),
            (f"{{{T1.upper()}}}", CARD_ID.replace("-", "")),
            (uuid.UUID(T1), uuid.UUID(CARD_ID)),
        ):
            with self.subTest(t=repr(good_t), c=repr(good_c)):
                conn = _AutocommitSpyConn(
                    session_tenant=T1, autocommit=False, handler=handler
                )
                with mock.patch.object(protect, "complete_protect") as cp:
                    out = protect.discharge_audience(
                        conn,
                        tenant_id=good_t,  # type: ignore[arg-type]
                        card_id=good_c,  # type: ignore[arg-type]
                        audience_idx=0,
                        actor_ref=" dean-rivera ",
                        reason=" fictional reason ",
                    )
                self.assertEqual(
                    out,
                    {
                        "card_id": CARD_ID,
                        "audience_idx": 0,
                        "status": "discharged",
                        "discharged_by": "dean-rivera",
                    },
                )
                self.assertIs(type(out["card_id"]), str)
                self.assertEqual(conn.pre_tx_queries, 0)
                self.assertEqual(conn.commits, 1)
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
                # Every SQL call received exact canonical lowercase str UUIDs.
                lock_params = conn.queries[1][1]
                self.assertEqual(lock_params, (T1, CARD_ID))
                self.assertIs(type(lock_params[0]), str)
                self.assertIs(type(lock_params[1]), str)
                upd_params = conn.queries[2][1]
                self.assertEqual(upd_params[2], T1)
                self.assertEqual(upd_params[3], CARD_ID)
                self.assertIs(type(upd_params[2]), str)
                self.assertIs(type(upd_params[3]), str)
                cp.assert_called_once_with(conn, tenant_id=T1, card_id=CARD_ID)


# ── Issue #3294 [P0]: reply_thread.py ────────────────────────────────────────


class Issue3294ReplyThreadTest(unittest.TestCase):
    """#3294: reply_thread.thread tenancy-first + canonical UUID + tx safety."""

    def test_cross_tenant_str_and_urn_uuid_tenant_rejected_before_any_db_touch(self):
        bad_tenants = (
            ("CrossTenantStr", CrossTenantStr(T2, T1)),
            ("TenantSwapStr", TenantSwapStr(T1, T2)),
            ("EvilUUID", EvilUUID(T1, T2)),
            ("urn_uuid", f"urn:uuid:{T1}"),
            ("padded", f" {T1} "),
            ("SubStr", SubStr(T1)),
            ("malformed_pii", _REAL_EMAIL),
            ("None", None),
        )
        for label, bad_t in bad_tenants:
            with self.subTest(tenant=label):
                cur = _TouchForbiddingCursor()
                with self.assertRaises(ValueError) as caught:
                    reply_thread.thread(
                        cur,
                        tenant_id=bad_t,  # type: ignore[arg-type]
                        endpoint=PHONE_FICTIONAL,
                        channel="sms",
                    )
                self.assertNotIn(_REAL_EMAIL, str(caught.exception))
                self.assertNotIn(f"urn:uuid:{T1}", str(caught.exception))

    def test_tenancy_checked_strictly_before_channel_and_endpoint_validation(self):
        for session_t, expected in (
            (None, "app.tenant_id"),
            (T2, "different campus"),
        ):
            for label, channel, endpoint in (
                ("email_channel", "email", PHONE_FICTIONAL),
                ("non_str_endpoint", "sms", None),
                ("blank_endpoint", "sms", ""),
                ("invisible_endpoint", "sms", "\u200b"),
                ("bidi_endpoint", "sms", f"\u202e{PHONE_FICTIONAL}"),
            ):
                with self.subTest(session=session_t, case=label):
                    conn = _AutocommitSpyConn(session_tenant=session_t, autocommit=False)
                    with self.assertRaises(ValueError) as caught:
                        reply_thread.thread(
                            conn,
                            tenant_id=T1,
                            endpoint=endpoint,  # type: ignore[arg-type]
                            channel=channel,
                        )
                    self.assertIn(expected, str(caught.exception))
                    self.assertEqual(
                        [q for q, _ in conn.queries],
                        ["SELECT spine.current_tenant()"],
                    )
                    self.assertEqual(conn.pre_tx_queries, 0)
                    self.assertEqual(conn.rollbacks, 1)
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_autocommit_false_idle_intrans_and_inerror_semantics(self):
        def ok_handler(q, params):
            if "FROM spine.delivery_projections" in q:
                return [(DELIVERY_ID, NOTICE_ID, CARD_ID)], 1
            raise AssertionError(f"unexpected SQL: {q}")

        # 1. autocommit=False, IDLE -> commits cleanly, never leaks INTRANS.
        conn_idle = _AutocommitSpyConn(
            session_tenant=T1,
            autocommit=False,
            initial_status=TransactionStatus.IDLE,
            handler=ok_handler,
        )
        got = reply_thread.thread(
            conn_idle, tenant_id=T1.upper(), endpoint=PHONE_FICTIONAL, channel="sms"
        )
        self.assertEqual(len(got), 1)
        self.assertEqual(got[0]["delivery_id"], DELIVERY_ID)
        self.assertEqual(conn_idle.pre_tx_queries, 0)
        self.assertEqual(conn_idle.commits, 1)
        self.assertEqual(conn_idle.info.transaction_status, TransactionStatus.IDLE)
        # All 3 tenant_id SQL bindings are exact canonical lowercase str.
        sql, params = conn_idle.queries[1]
        self.assertIn("FROM spine.delivery_projections", sql)
        self.assertEqual(params[:3], (T1, T1, T1))
        for p in params[:3]:
            self.assertIs(type(p), str)

        # 2. autocommit=False, INTRANS -> uses savepoint, preserves caller INTRANS.
        conn_tx = _AutocommitSpyConn(
            session_tenant=T1,
            autocommit=False,
            initial_status=TransactionStatus.INTRANS,
            handler=ok_handler,
        )
        got_tx = reply_thread.thread(
            conn_tx, tenant_id=f"{{{T1.upper()}}}", endpoint=PHONE_FICTIONAL, channel="sms"
        )
        self.assertEqual(len(got_tx), 1)
        self.assertEqual(conn_tx.savepoints, 1)
        self.assertEqual(conn_tx.commits, 0)
        self.assertEqual(conn_tx.info.transaction_status, TransactionStatus.INTRANS)

        # 3. Post-guard DB failure inside INTRANS still fails open to [] and keeps INTRANS.
        def failing_handler(q, params):
            raise RuntimeError(f"boom {PHONE_FICTIONAL}")

        conn_fail = _AutocommitSpyConn(
            session_tenant=T1,
            autocommit=False,
            initial_status=TransactionStatus.INTRANS,
            handler=failing_handler,
        )
        with self.assertLogs("packages.spine.reply_thread", level="WARNING") as logs:
            self.assertEqual(
                reply_thread.thread(
                    conn_fail, tenant_id=T1, endpoint=PHONE_FICTIONAL, channel="sms"
                ),
                [],
            )
        self.assertEqual(conn_fail.info.transaction_status, TransactionStatus.INTRANS)
        self.assertIn("RuntimeError", logs.output[0])
        self.assertNotIn(PHONE_FICTIONAL, logs.output[0])

        # 4. INERROR / ACTIVE / UNKNOWN refused loudly BEFORE touching DB.
        for bad_status in (
            TransactionStatus.INERROR,
            TransactionStatus.ACTIVE,
            TransactionStatus.UNKNOWN,
        ):
            with self.subTest(status=bad_status):
                conn_err = _AutocommitSpyConn(
                    session_tenant=T1,
                    autocommit=False,
                    initial_status=bad_status,
                )
                with self.assertRaises(RuntimeError):
                    reply_thread.thread(
                        conn_err, tenant_id=T1, endpoint=PHONE_FICTIONAL, channel="sms"
                    )
                self.assertEqual(conn_err.queries, [])


# ── Issue #3294 [P0]: access.py ──────────────────────────────────────────────


def _valid_member_view_payload(**overrides) -> dict:
    base = {
        "scope": "console.card_ledger",
        "route": "GET /api/console/cards/{card_id}/ledger",
        "purpose": "read one card's sealed record",
        "seat": "dean-rivera",
        "subjects": {"card": [CARD_ID]},
        "count": 1,
        "at": datetime.now(timezone.utc).isoformat(),
    }
    base.update(overrides)
    return base


def _valid_export_payload(**overrides) -> dict:
    base = {
        "scope": "console.card_export",
        "route": "GET /api/console/cards/{card_id}/export",
        "purpose": "export the sealed proof for offline verification",
        "seat": "dean-rivera",
        "subjects": {"card": [CARD_ID]},
        "count": 1,
        "at": datetime.now(timezone.utc).isoformat(),
        "tenant": T1,
        "events": 2,
        "as_of": "cp-1",
    }
    base.update(overrides)
    return base


class Issue3294AccessStageSealTest(unittest.TestCase):
    """#3294: access.stage / access.seal / access.seal_page hardening."""

    def test_cross_tenant_str_and_urn_uuid_tenant_rejected_before_any_sql(self):
        bad_tenants = (
            ("CrossTenantStr", CrossTenantStr(T2, T1)),
            ("TenantSwapStr", TenantSwapStr(T1, T2)),
            ("EvilUUID", EvilUUID(T1, T2)),
            ("urn_uuid", f"urn:uuid:{T1}"),
            ("padded", f" {T1} "),
            ("SubStr", SubStr(T1)),
            ("malformed_pii", _REAL_EMAIL),
            ("None", None),
        )
        seat = SimpleNamespace(handle="dean-rivera")
        for label, bad_t in bad_tenants:
            with self.subTest(entry="stage", tenant=label):
                cur = _TouchForbiddingCursor()
                with self.assertRaises(access.Refused) as caught:
                    access.stage(
                        cur,
                        tenant_id=bad_t,  # type: ignore[arg-type]
                        literal=access.MEMBER_VIEW,
                        card_id=None,
                        payload=_valid_member_view_payload(),
                        actor={"type": "human", "ref": "dean-rivera"},
                    )
                self.assertNotIn(_REAL_EMAIL, str(caught.exception))

            with self.subTest(entry="seal", tenant=label):
                cur = _TouchForbiddingCursor()
                with self.assertRaises(access.Refused) as caught:
                    access.seal(
                        cur,
                        "GET /api/console/cards/{card_id}/ledger",
                        tenant_id=bad_t,  # type: ignore[arg-type]
                        seat=seat,
                        subjects={"card": [CARD_ID]},
                    )
                self.assertNotIn(_REAL_EMAIL, str(caught.exception))

            with self.subTest(entry="seal_page", tenant=label):
                with (
                    mock.patch.object(
                        access.psycopg,
                        "connect",
                        side_effect=AssertionError("connect must not run on bad tenant_id"),
                    ),
                    self.assertLogs("packages.spine.access", level="WARNING") as logs,
                ):
                    access.seal_page(
                        "GET /r/{receipt}",
                        tenant_id=bad_t,  # type: ignore[arg-type]
                        subjects={"report": [CARD_ID]},
                    )
                self.assertIn("ValueError", logs.output[0])
                self.assertNotIn(_REAL_EMAIL, logs.output[0])

    def test_stage_checks_tenancy_strictly_before_literal_card_payload_pii_and_json(self):
        for session_t in (None, T2):
            for label, kwargs in (
                (
                    "bad_literal",
                    {
                        "literal": "not.registered",
                        "card_id": None,
                        "payload": {},
                        "actor": {},
                    },
                ),
                (
                    "card_scope_mismatch",
                    {
                        "literal": access.MEMBER_VIEW,
                        "card_id": CARD_ID,
                        "payload": _valid_member_view_payload(),
                        "actor": {"type": "human", "ref": "dean-rivera"},
                    },
                ),
                (
                    "urn_card_id",
                    {
                        "literal": access.EXPORT,
                        "card_id": f"urn:uuid:{CARD_ID}",
                        "payload": _valid_export_payload(),
                        "actor": {"type": "human", "ref": "dean-rivera"},
                    },
                ),
                (
                    "pii_in_payload",
                    {
                        "literal": access.MEMBER_VIEW,
                        "card_id": None,
                        "payload": _valid_member_view_payload(purpose=f"reach {_REAL_EMAIL}"),
                        "actor": {"type": "human", "ref": "dean-rivera"},
                    },
                ),
                (
                    "unserializable_payload",
                    {
                        "literal": access.MEMBER_VIEW,
                        "card_id": None,
                        "payload": _valid_member_view_payload(purpose=object()),
                        "actor": {"type": "human", "ref": "dean-rivera"},
                    },
                ),
            ):
                with self.subTest(session=session_t, case=label):
                    conn = _AutocommitSpyConn(session_tenant=session_t, autocommit=True)
                    with self.assertRaises(access.Refused) as caught:
                        access.stage(conn, tenant_id=T1, **kwargs)
                    self.assertIn("bound tenant", str(caught.exception))
                    self.assertEqual(
                        [q for q, _ in conn.queries],
                        ["SELECT spine.current_tenant()"],
                    )

    def test_seal_checks_tenancy_strictly_before_route_and_seat_validation(self):
        for session_t in (None, T2):
            for label, route, seat, kwargs in (
                ("unclassified_route", "GET /healthz", None, {}),
                (
                    "missing_export_seat",
                    "GET /api/console/cards/{card_id}/export",
                    None,
                    {"card_id": CARD_ID},
                ),
                (
                    "urn_card_id_export",
                    "GET /api/console/cards/{card_id}/export",
                    SimpleNamespace(handle="dean-rivera"),
                    {
                        "card_id": f"urn:uuid:{CARD_ID}",
                        "extra": {"tenant": T1, "events": 1, "as_of": "cp-1"},
                    },
                ),
            ):
                with self.subTest(session=session_t, case=label):
                    conn = _AutocommitSpyConn(session_tenant=session_t, autocommit=True)
                    with self.assertRaises(access.Refused) as caught:
                        access.seal(conn, route, tenant_id=T1, seat=seat, **kwargs)
                    self.assertIn("bound tenant", str(caught.exception))
                    self.assertEqual(
                        [q for q, _ in conn.queries],
                        ["SELECT spine.current_tenant()"],
                    )

    def test_stage_and_seal_reject_urn_uuid_and_subclass_card_id_before_insert(self):
        bad_cards = (
            ("urn_uuid", f"urn:uuid:{CARD_ID}"),
            ("CrossTenantStr", CrossTenantStr(CARD_ID, CARD_ID)),
            ("SubStr", SubStr(CARD_ID)),
            ("EvilUUID", EvilUUID(CARD_ID, CARD_ID)),
            ("padded", f" {CARD_ID} "),
            ("malformed_pii", _REAL_EMAIL),
        )
        seat = SimpleNamespace(handle="dean-rivera")
        for label, bad_card in bad_cards:
            with self.subTest(entry="stage", card=label):
                conn = _AutocommitSpyConn(session_tenant=T1, autocommit=True)
                with self.assertRaises(access.Refused) as caught:
                    access.stage(
                        conn,
                        tenant_id=T1,
                        literal=access.EXPORT,
                        card_id=bad_card,  # type: ignore[arg-type]
                        payload=_valid_export_payload(),
                        actor={"type": "human", "ref": "dean-rivera"},
                    )
                self.assertEqual(
                    [q for q, _ in conn.queries],
                    ["SELECT spine.current_tenant()"],
                )
                self.assertNotIn(_REAL_EMAIL, str(caught.exception))

            with self.subTest(entry="seal", card=label):
                conn = _AutocommitSpyConn(session_tenant=T1, autocommit=True)
                with self.assertRaises(access.Refused) as caught:
                    access.seal(
                        conn,
                        "GET /api/console/cards/{card_id}/export",
                        tenant_id=T1,
                        seat=seat,
                        card_id=bad_card,  # type: ignore[arg-type]
                        subjects={"card": [CARD_ID]},
                        extra={"tenant": T1, "events": 2, "as_of": "cp-1"},
                    )
                self.assertEqual(
                    [q for q, _ in conn.queries],
                    ["SELECT spine.current_tenant()"],
                )
                self.assertNotIn(_REAL_EMAIL, str(caught.exception))

    def test_stage_rejects_dict_and_str_subclasses_in_payload_actor_subjects(self):
        class _FlipDict(dict):
            pass

        for label, payload, actor in (
            ("payload_subclass", _FlipDict(_valid_member_view_payload()), {"type": "human", "ref": "dean-rivera"}),
            ("actor_subclass", _valid_member_view_payload(), _FlipDict({"type": "human", "ref": "dean-rivera"})),
            ("seat_benign_pii", _valid_member_view_payload(seat=BenignPiiStr(_REAL_EMAIL)), {"type": "human", "ref": "dean-rivera"}),
            ("subjects_subclass", _valid_member_view_payload(subjects=_FlipDict({"card": [CARD_ID]})), {"type": "human", "ref": "dean-rivera"}),
            ("subject_item_subclass", _valid_member_view_payload(subjects={"card": [SubStr(CARD_ID)]}), {"type": "human", "ref": "dean-rivera"}),
        ):
            with self.subTest(case=label):
                conn = _AutocommitSpyConn(session_tenant=T1, autocommit=True)
                with self.assertRaises(access.Refused):
                    access.stage(
                        conn,
                        tenant_id=T1,
                        literal=access.MEMBER_VIEW,
                        card_id=None,
                        payload=payload,
                        actor=actor,
                    )
                self.assertEqual(
                    [q for q, _ in conn.queries],
                    ["SELECT spine.current_tenant()"],
                )

    def test_seal_checks_tenancy_once_binds_canonical_uuids_and_routes_through_stage(self):
        conn = _AutocommitSpyConn(session_tenant=T1, autocommit=True)
        seat = SimpleNamespace(handle="dean-rivera")
        access.seal(
            conn,
            "GET /api/console/cards/{card_id}/export",
            tenant_id=f"{{{T1.upper()}}}",
            seat=seat,
            card_id=CARD_ID.upper(),
            subjects={"card": [CARD_ID]},
            extra={"tenant": T1, "events": 2, "as_of": "cp-1"},
        )
        # Exactly one tenancy query + one INSERT.
        self.assertEqual(len(conn.queries), 2)
        self.assertEqual(conn.queries[0][0], "SELECT spine.current_tenant()")
        ins_sql, ins_params = conn.queries[1]
        self.assertTrue(ins_sql.startswith("INSERT INTO spine.event_staging"))
        self.assertEqual(ins_params[:3], (T1, CARD_ID, access.EXPORT))
        self.assertIs(type(ins_params[0]), str)
        self.assertIs(type(ins_params[1]), str)
        self.assertIs(type(ins_params[2]), str)
        self.assertIs(type(ins_params[3]), str)

        # Patching access.stage still intercepts access.seal cleanly.
        conn2 = _AutocommitSpyConn(session_tenant=T1, autocommit=True)
        with mock.patch.object(access, "stage", side_effect=RuntimeError("fault")):
            with self.assertRaisesRegex(RuntimeError, "fault"):
                access.seal(
                    conn2,
                    "GET /api/console/cards/{card_id}/ledger",
                    tenant_id=T1,
                    seat=seat,
                    subjects={"card": [CARD_ID]},
                )

    def test_stage_blocks_nested_flip_dict_unicode_confusables_nan_and_cycles(self):
        class _FlipNestedDict(dict):
            """Nested dict subclass returning clean on first json.dumps and
            real PII on the second json.dumps."""

            def __init__(self):
                super().__init__({"note": "clean"})
                self._calls = 0

            def items(self):
                self._calls += 1
                if self._calls == 1:
                    return [("note", "clean")]
                return [("note", _REAL_EMAIL)]

        class _SubFloat(float):
            pass

        class _SubList(list):
            pass

        fullwidth_email = _asm("alice", "\uff20", "realcampus", ".org")
        fullwidth_phone = _asm("\uff0b\uff11", "\uff14\uff11\uff15", "\uff18\uff16\uff17", "\uff15\uff13\uff10\uff19")
        zwsp_email = _asm("alice", "\u200b", "@", "realcampus", ".org")

        cyclic: dict[str, object] = {}
        cyclic["self"] = cyclic

        deep: dict[str, object] = {"leaf": "ok"}
        for _ in range(25):
            deep = {"n": deep}

        for label, payload in (
            ("flip_nested_dict", _valid_export_payload(as_of=_FlipNestedDict())),
            ("nested_sublist", _valid_export_payload(as_of=_SubList(["clean"]))),
            ("nested_subfloat", _valid_export_payload(events=_SubFloat(1.0))),
            ("nested_benign_pii_str", _valid_export_payload(as_of=BenignPiiStr(_REAL_EMAIL))),
            ("fullwidth_at_email", _valid_export_payload(as_of=fullwidth_email)),
            ("fullwidth_phone", _valid_export_payload(as_of=fullwidth_phone)),
            ("zwsp_email", _valid_export_payload(as_of=zwsp_email)),
            ("nan_float", _valid_export_payload(events=float("nan"))),
            ("pos_inf_float", _valid_export_payload(events=float("inf"))),
            ("neg_inf_float", _valid_export_payload(events=float("-inf"))),
            ("circular_ref", _valid_export_payload(as_of=cyclic)),
            ("excessive_depth", _valid_export_payload(as_of=deep)),
            ("non_str_nested_key", _valid_export_payload(as_of={1: "v"})),
        ):
            with self.subTest(case=label):
                conn = _AutocommitSpyConn(session_tenant=T1, autocommit=True)
                with self.assertRaises(access.Refused):
                    access.stage(
                        conn,
                        tenant_id=T1,
                        literal=access.EXPORT,
                        card_id=CARD_ID,
                        payload=payload,
                        actor={"type": "human", "ref": "dean-rivera"},
                    )
                self.assertEqual(
                    [q for q, _ in conn.queries],
                    ["SELECT spine.current_tenant()"],
                )

    def test_seal_refuses_extra_overwriting_common_fields_and_bad_subjects(self):
        seat = SimpleNamespace(handle="dean-rivera")

        class _EvilHashStr(str):
            def __hash__(self):
                raise AssertionError("__hash__ must not execute on str subclass")

            def __lt__(self, other):
                raise AssertionError("__lt__ must not execute on str subclass")

        # extra may NEVER overwrite _COMMON fields or pass keys outside _EXTRA[literal].
        for label, route, extra, card_id in (
            ("member_view_overwrite_seat", "GET /api/console/cards/{card_id}/ledger", {"seat": "spoofed"}, None),
            ("member_view_overwrite_count", "GET /api/console/cards/{card_id}/ledger", {"count": 0}, None),
            ("export_overwrite_seat", "GET /api/console/cards/{card_id}/export", {"tenant": T1, "events": 1, "as_of": "cp-1", "seat": "spoofed"}, CARD_ID),
            ("export_unknown_key", "GET /api/console/cards/{card_id}/export", {"tenant": T1, "events": 1, "as_of": "cp-1", "rogue": 1}, CARD_ID),
            ("export_non_str_key", "GET /api/console/cards/{card_id}/export", {1: "bad"}, CARD_ID),
        ):
            with self.subTest(extra_case=label):
                conn = _AutocommitSpyConn(session_tenant=T1, autocommit=True)
                with self.assertRaises(access.Refused):
                    access.seal(
                        conn,
                        route,
                        tenant_id=T1,
                        seat=seat,
                        card_id=card_id,
                        subjects={"card": [CARD_ID]},
                        extra=extra,  # type: ignore[arg-type]
                    )
                self.assertEqual(
                    [q for q, _ in conn.queries],
                    ["SELECT spine.current_tenant()"],
                )

        # subjects refuses unhashable dicts, mixed int/str, and str subclasses with Refused (never raw TypeError).
        for label, bad_subjects in (
            ("unhashable_dict", {"card": [{"k": "v"}]}),
            ("mixed_int_str", {"card": [CARD_ID, 123]}),
            ("evil_hash_str_subclass", {"card": [_EvilHashStr(CARD_ID)]}),
            ("unknown_kind", {"rogue_kind": [CARD_ID]}),
        ):
            with self.subTest(subjects_case=label):
                conn = _AutocommitSpyConn(session_tenant=T1, autocommit=True)
                with self.assertRaises(access.Refused):
                    access.seal(
                        conn,
                        "GET /api/console/cards/{card_id}/ledger",
                        tenant_id=T1,
                        seat=seat,
                        subjects=bad_subjects,  # type: ignore[arg-type]
                    )
                self.assertEqual(
                    [q for q, _ in conn.queries],
                    ["SELECT spine.current_tenant()"],
                )

    def test_seal_page_sanitizes_unregistered_route_in_warning_log(self):
        poison_route = f"GET /secret/{_REAL_EMAIL}\nINJECTED"
        with (
            mock.patch.dict("os.environ", {"SPINE_DATABASE_URL": "fictional-db"}),
            mock.patch.object(
                access.psycopg,
                "connect",
                side_effect=RuntimeError("down"),
            ),
            self.assertLogs("packages.spine.access", level="WARNING") as logs,
        ):
            access.seal_page(
                poison_route,
                tenant_id=T1,
                subjects={"report": [CARD_ID]},
            )
        self.assertEqual(
            logs.output[0].split(":", 2)[-1],
            "access seal failed (RuntimeError) on <unregistered-route>",
        )
        self.assertNotIn(_REAL_EMAIL, logs.output[0])
        self.assertNotIn("INJECTED", logs.output[0])


if __name__ == "__main__":
    unittest.main()
