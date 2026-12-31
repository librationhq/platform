"""Issue #2500 witness — empty-string reporter_ref/person_ref erasure parity.

Post-#2388 (`worker._pending_cards`, `understand/prompts._reports`,
`escalation.sweep_stale`, `understand/runs._slice_already_shredded`,
`understand/runs.record_step`, and `envelope._lock_slice`) all fold empty-string
`''` into the `'anonymous'` DEK slice alongside `NULL` and literal `'anonymous'`
via `COALESCE(NULLIF(ref, ''), 'anonymous')` / `ref or 'anonymous'`.

Before this cure, `packages/spine/store/envelope.py` had a sentinel split:
  - `_CONTENT_OF_CLASS` matched only `reporter_ref = %s OR (%s = 'anonymous'
    AND reporter_ref IS NULL)` (and the same for `ai_prose.person_ref`),
    omitting `''`.
  - `ensure_envelope` stored a raw `person_ref = ''` without normalizing to
    `'anonymous'` even though `_lock_slice` locked `'anonymous'`.
  - `shred_envelope` resolved `slice_` by raw `person_ref = %s` only, so a
    legacy `dek_registry.person_ref = ''` row was split from sibling
    `'anonymous'` envelopes on the same card.

Kill table — failure modes refused by this witness:
  1. Mixed anonymous card (`NULL` + `''` + `'anonymous'` reports and `ai_prose`):
     `shred_envelope()` returns success and stamps `shredded_at` while leaving
     plaintext `spine.reports.content_text` and `spine.ai_prose.prose` for `''`
     unshredded.
     -> Refused by `EnvelopeEmptyRefOfflineContract`
        (`test_mixed_anonymous_card_erases_empty_string_reports_and_ai_prose`)
        and `EnvelopeEmptyRefLivePgWitness`
        (`test_mixed_anonymous_card_erases_null_empty_and_literal_without_touching_named_or_whitespace`).
  2. Sole `reporter_ref = ''` / `person_ref = ''` slice under `'anonymous'` DEK:
     `shred_envelope()` raises `ValueError("shred erased no content ...")` and
     refuses erasure in either direction (`report_content` or `ai_prose`).
     -> Refused by `EnvelopeEmptyRefOfflineContract`
        (`test_sole_empty_string_ref_shreds_without_value_error`)
        and `EnvelopeEmptyRefLivePgWitness`
        (`test_sole_empty_string_ref_erases_report_and_ai_prose_without_value_error`).
  3. `ensure_envelope(..., person_ref="")` creates a split `person_ref = ''`
     envelope separate from `'anonymous'`, or a pre-existing legacy
     `dek_registry.person_ref = ''` row splits from sibling `'anonymous'`
     envelopes during `shred_envelope()`.
     -> Refused by `EnvelopeEmptyRefOfflineContract`
        (`test_ensure_envelope_empty_ref_and_legacy_empty_dek_stay_unified`)
        and `EnvelopeEmptyRefLivePgWitness`
        (`test_ensure_envelope_empty_person_ref_and_legacy_empty_dek_slice_shred_atomically`).
  4. Sentinel over-erasure or broken refusal: shredding `'anonymous'` touches a
     named reporter or a whitespace-only legacy `reporter_ref = '   '` row/DEK;
     shredding a named reporter touches `NULL` / `''` / `'anonymous'`; or an
     orphan `'anonymous'` DEK with no `NULL` / `''` / `'anonymous'` backing rows
     silently succeeds instead of raising `ValueError`.
     -> Refused by `EnvelopeEmptyRefOfflineContract`
        (`test_named_and_whitespace_isolation_and_ghost_refusal`)
        and `EnvelopeEmptyRefLivePgWitness`
        (`test_anonymous_ghost_dek_still_refuses_and_rolls_back_when_no_null_empty_or_literal_row`).
  5. Post-shred legacy `dek_registry.person_ref = ''` row missed by
     `understand/runs._slice_already_shredded`: `record_step()` mints a brand-
     new live `ai_prose` DEK and stores plaintext paraphrase after erasure.
     -> Refused by `EnvelopeEmptyRefOfflineContract`
        (`test_runs_slice_already_shredded_and_record_step_honor_legacy_empty_dek`)
        and `EnvelopeEmptyRefLivePgWitness`
        (`test_runs_record_step_withholds_after_legacy_empty_dek_shred`).
  6. `ensure_envelope()` bypasses a shredded legacy `person_ref = ''` row
     (resurrection) or misses a live legacy `person_ref = ''` row (minting a
     duplicate live `'anonymous'` DEK, D-022.3 breach).
     -> Refused by `EnvelopeEmptyRefOfflineContract`
        (`test_ensure_envelope_refuses_legacy_shredded_resurrection_and_reuses_live_legacy_dek`)
        and `EnvelopeEmptyRefLivePgWitness`
        (`test_ensure_envelope_refuses_legacy_shredded_resurrection_and_reuses_live_legacy_dek_pg`).
  7. `worker._pending_cards`, `understand/prompts._reports`, and
     `escalation.sweep_stale` compare raw `d.person_ref` against normalized
     `COALESCE(NULLIF(r.reporter_ref, ''), 'anonymous')`, missing shredded
     legacy `d.person_ref = ''` DEKs (dispatching erased cards to the LLM wire
     and paging humans indefinitely).
     -> Refused by `EnvelopeEmptyRefOfflineContract`
        (`test_worker_prompts_and_escalation_honor_shredded_legacy_empty_dek`)
        and `EnvelopeEmptyRefLivePgWitness`
        (`test_worker_prompts_and_escalation_honor_shredded_legacy_empty_dek_pg`).

Fictional data only (`@example.edu`). Explicit fixed clocks only.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
import pathlib
import re
import sys
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import escalation  # noqa: E402
from packages.spine import worker  # noqa: E402
from packages.spine.store import envelope  # noqa: E402
from packages.spine.store.envelope import (  # noqa: E402
    ensure_envelope,
    shred_envelope,
)
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand import contracts as C  # noqa: E402
from packages.spine.understand import prompts as P  # noqa: E402
from packages.spine.understand import runs as R  # noqa: E402
from packages.spine.understand.runs import record_step, report_ref  # noqa: E402

T1 = db_util.TENANT
FIXED_NOW = datetime(2026, 9, 15, 16, 0, tzinfo=timezone.utc)
PERSON_NAMED = "member-2500-named@example.edu"
WHITESPACE_REF = "   "


def _norm_sql(sql: str) -> str:
    return " ".join(sql.split())


def _pg_regex_to_python(pattern: str) -> str:
    out = re.sub(
        r"\\U([0-9A-Fa-f]{8})",
        lambda m: chr(int(m.group(1), 16)),
        pattern,
    )
    return re.sub(
        r"\\u([0-9A-Fa-f]{4})",
        lambda m: chr(int(m.group(1), 16)),
        out,
    )


#: The rule as `store/envelope.py` writes it for a report's keys, whole: a list
#: without '' or without one of the nameless spellings is not this rule.
_KEYS_OF_THE_REPORTER = (
    "d.person_ref = any (case "
    "when r.reporter_ref is null or r.reporter_ref in ('', 'anonymous') "
    "then array['anonymous', ''] else array[r.reporter_ref] end)"
)


def _sql_matches_legacy_empty_dek_person(low: str) -> bool:
    """True iff the emitted SQL normalizes or explicitly includes d.person_ref = ''."""
    return (
        _KEYS_OF_THE_REPORTER in low
        or "d.person_ref = ''" in low
        or "nullif(d.person_ref, '')" in low
        or "person_ref = ''" in low
        or "nullif(person_ref, '')" in low
    )


def _scrub_matches_row(
    sql: str,
    *,
    col: str,
    row_tenant: str,
    row_card: str | None,
    row_ref: str | None,
    params: tuple,
) -> bool:
    """Faithfully evaluate envelope._CONTENT_OF_CLASS's emitted SQL predicate."""
    low = _norm_sql(sql).lower()
    if len(params) != 4:
        raise AssertionError(f"expected 4 params in scrub SQL, got {len(params)}: {low}")
    tenant_id, card_id, ref_eq, sentinel = params
    if row_tenant != tenant_id:
        return False
    if card_id is None or row_card != card_id:
        return False

    # Direct SQL equality: col = %s (false when row_ref is NULL)
    if row_ref is not None and row_ref == ref_eq:
        return True

    # Sentinel branch: %s = 'anonymous' AND ...
    if sentinel == "anonymous":
        if f"btrim({col})" in low or f"trim({col})" in low:
            # Would wrongly swallow whitespace-only refs if ever introduced.
            if row_ref is None or row_ref.strip() == "":
                return True
        if f"nullif({col}, '') is null" in low:
            if row_ref is None or row_ref == "":
                return True
        if f"{col} is null" in low and row_ref is None:
            return True
        if f"{col} = ''" in low and row_ref == "":
            return True
    return False


class _FakeTransaction:
    def __init__(self, conn: _InMemoryEnvelopeConn):
        self._conn = conn
        self._snap = None

    def __enter__(self):
        self._snap = (
            [dict(r) for r in self._conn.reports],
            [dict(p) for p in self._conn.ai_prose],
            [dict(d) for d in self._conn.deks],
        )
        return self

    def __exit__(self, exc_type, exc, tb):
        if exc_type is not None and self._snap is not None:
            self._conn.reports, self._conn.ai_prose, self._conn.deks = self._snap
        return False


class _InMemoryEnvelopeConn:
    """Zero-DB fake executing envelope.py's actual emitted SQL predicates."""

    def __init__(self, *, session_tenant: str = T1):
        self.session_tenant = session_tenant
        self.cards: list[dict] = []
        self.reports: list[dict] = []
        self.ai_runs: list[dict] = []
        self.ai_prose: list[dict] = []
        self.staged_events: list[dict] = []
        self.deks: list[dict] = []
        self.appeals: list[dict] = []
        self.escalation_tasks: list[dict] = []
        self.now: datetime = FIXED_NOW
        self.executed: list[tuple[str, tuple]] = []

    def transaction(self):
        return _FakeTransaction(self)

    def cursor(self):
        return _InMemoryEnvelopeCursor(self)


class _InMemoryEnvelopeCursor:
    def __init__(self, conn: _InMemoryEnvelopeConn):
        self._conn = conn
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql: str, params=()):
        params = tuple(params)
        self._conn.executed.append((sql, params))
        low = _norm_sql(sql).lower()
        self.rowcount = 0

        if (
            "spine.current_tenant()" in low
            or "current_setting('app.tenant_id', true)" in low
        ):
            self._rows = [(self._conn.session_tenant,)]
            return

        if "pg_advisory_xact_lock(" in low or "pg_advisory_xact_lock_shared(" in low:
            self._rows = [(None,)]
            return

        # ensure_envelope lookup (pre-fix 2-col/4-param OR cured 3-col/5-param)
        if low.startswith("select dek_id, wrapped_dek from spine.dek_registry"):
            tenant_id, person_ref, data_class, card_id = params
            matched = [
                (d["dek_id"], d["wrapped_dek"])
                for d in self._conn.deks
                if d["tenant_id"] == tenant_id
                and d["person_ref"] == person_ref
                and d["data_class"] == data_class
                and d["card_id"] == card_id
                and d["shredded_at"] is None
            ]
            self._rows = matched[:1]
            return

        if low.startswith(
            "select dek_id, wrapped_dek, shredded_at from spine.dek_registry"
        ):
            if len(params) == 5:
                tenant_id, person_ref, sentinel, data_class, card_id = params
                matches_empty = _sql_matches_legacy_empty_dek_person(low)
            elif len(params) == 4:
                tenant_id, person_ref, data_class, card_id = params
                sentinel = None
                matches_empty = "coalesce(nullif(person_ref, ''), 'anonymous')" in low
            else:
                raise AssertionError(f"unexpected ensure_envelope params: {params!r}")
            matched_rows = []
            for d in self._conn.deks:
                if (
                    d["tenant_id"] != tenant_id
                    or d["data_class"] != data_class
                    or d["card_id"] != card_id
                ):
                    continue
                hit = d["person_ref"] == person_ref or (
                    matches_empty
                    and (sentinel == "anonymous" or person_ref == "anonymous")
                    and d["person_ref"] == ""
                )
                if hit:
                    matched_rows.append(d)
            if "(shredded_at is not null) desc" in low:
                matched_rows.sort(
                    key=lambda d: (
                        0 if d["shredded_at"] is not None else 1,
                        1 if d["person_ref"] == "" else 0,
                    )
                )
            self._rows = [
                (d["dek_id"], d["wrapped_dek"], d["shredded_at"])
                for d in matched_rows[:1]
            ]
            return

        # ensure_envelope insert
        if low.startswith("insert into spine.dek_registry"):
            tenant_id, person_ref, data_class, card_id, salt, salt_com = params
            for existing in self._conn.deks:
                if (
                    existing["tenant_id"] == tenant_id
                    and existing["person_ref"] == person_ref
                    and existing["data_class"] == data_class
                    and existing["card_id"] == card_id
                ):
                    raise psycopg.errors.UniqueViolation(
                        'duplicate key value violates unique constraint "dek_envelope_unique"'
                    )
            dek_id = str(uuid.uuid4())
            self._conn.deks.append(
                {
                    "dek_id": dek_id,
                    "tenant_id": tenant_id,
                    "person_ref": person_ref,
                    "data_class": data_class,
                    "card_id": card_id,
                    "wrapped_dek": bytes(salt),
                    "salt_commitment": bytes(salt_com),
                    "shredded_at": None,
                }
            )
            self._rows = [(dek_id,)]
            return

        # runs._slice_already_shredded query
        if low.startswith("select shredded_at from spine.dek_registry"):
            if len(params) == 3:
                tenant_id, person_ref, card_id = params
                sentinel = None
                matches_empty = "coalesce(nullif(person_ref, ''), 'anonymous')" in low
            elif len(params) == 4:
                tenant_id, person_ref, sentinel, card_id = params
                matches_empty = _sql_matches_legacy_empty_dek_person(low)
            else:
                raise AssertionError(
                    f"unexpected _slice_already_shredded params: {params!r}"
                )
            classes = tuple(
                c for c in ("ai_prose", "report_content") if f"'{c}'" in low
            )
            matched = []
            for d in self._conn.deks:
                if (
                    d["tenant_id"] != tenant_id
                    or d["card_id"] != card_id
                    or d["data_class"] not in classes
                ):
                    continue
                hit = d["person_ref"] == person_ref or (
                    matches_empty
                    and (sentinel == "anonymous" or person_ref == "anonymous")
                    and d["person_ref"] == ""
                )
                if hit:
                    matched.append((d["shredded_at"],))
            self._rows = matched
            return

        # runs._prose_slice query
        if "select distinct card_id, reporter_ref from spine.reports" in low:
            tenant_id, ids = params
            seen = set()
            rows = []
            for rep in self._conn.reports:
                if rep["tenant_id"] == tenant_id and rep.get("report_id") in ids:
                    key = (rep["card_id"], rep["reporter_ref"])
                    if key not in seen:
                        seen.add(key)
                        rows.append(key)
            self._rows = rows
            return

        # runs.record_step INSERTs
        if low.startswith("insert into spine.ai_runs"):
            run_id = str(uuid.uuid4())
            self._conn.ai_runs.append(
                {"run_id": run_id, "output": json.loads(params[7]), "params": params}
            )
            self._rows = [(run_id,)]
            return

        if low.startswith("insert into spine.ai_prose"):
            self._conn.ai_prose.append(
                {
                    "run_id": params[0],
                    "tenant_id": params[1],
                    "card_id": params[2],
                    "person_ref": params[3],
                    "prose": json.loads(params[4]),
                }
            )
            self._rows = []
            return

        if low.startswith("insert into spine.event_staging"):
            self._conn.staged_events.append(
                {
                    "tenant_id": params[0],
                    "card_id": params[1],
                    "literal": params[2],
                    "payload": json.loads(params[3]),
                }
            )
            self._rows = []
            return

        # worker._pending_cards query
        if "from spine.cards c" in low and "join spine.reports r" in low:
            tenant_id, pattern_param, limit = params
            matches_legacy_dek = _sql_matches_legacy_empty_dek_person(low)
            grouped: dict[tuple[datetime, str], list[dict]] = {}
            for card in self._conn.cards:
                if card["tenant_id"] != tenant_id:
                    continue
                if card["base"] not in ("received", "understanding"):
                    continue
                for rep in self._conn.reports:
                    if rep["tenant_id"] != card["tenant_id"]:
                        continue
                    if rep["card_id"] != card["card_id"]:
                        continue
                    if re.sub(_pg_regex_to_python(pattern_param), "", rep["content_text"] or "") == "":
                        continue
                    if self._has_shredded_report_dek(
                        tenant_id=rep["tenant_id"],
                        card_id=rep["card_id"],
                        reporter_ref=rep["reporter_ref"],
                        matches_legacy_empty_dek=matches_legacy_dek,
                    ):
                        continue
                    grouped.setdefault(
                        (card["created_at"], card["card_id"]), []
                    ).append(rep)
            out = []
            for (_created, cid), reps in sorted(grouped.items()):
                reps_sorted = sorted(
                    reps, key=lambda r: (r["received_at"], r["report_id"])
                )
                out.append((cid, [r["report_id"] for r in reps_sorted]))
            self._rows = out[:limit]
            return

        # prompts._reports query
        if "from spine.reports" in low and "content_text" in low:
            tenant_id, card_id, pattern_param = params
            matches_legacy_dek = _sql_matches_legacy_empty_dek_person(low)
            matched = []
            for rep in self._conn.reports:
                if rep["tenant_id"] != tenant_id or rep["card_id"] != card_id:
                    continue
                if re.sub(_pg_regex_to_python(pattern_param), "", rep["content_text"] or "") == "":
                    continue
                if self._has_shredded_report_dek(
                    tenant_id=rep["tenant_id"],
                    card_id=rep["card_id"],
                    reporter_ref=rep["reporter_ref"],
                    matches_legacy_empty_dek=matches_legacy_dek,
                ):
                    continue
                matched.append(rep)
            matched.sort(key=lambda r: (r["received_at"], r["report_id"]))
            self._rows = [
                (
                    r["received_at"],
                    r["source_channel"],
                    r["verification_tier"],
                    r["content_text"],
                )
                for r in matched
            ]
            return

        # escalation.sweep_stale queries
        if "from spine.send_policy" in low:
            key = params[0]
            if key == "approval_escalation":
                self._rows = [({"urgent_minutes": 30, "routine_minutes": 240},)]
            elif key == "waiting_card_escalation":
                self._rows = [({"minutes": 240},)]
            else:
                self._rows = []
            return

        if (
            "from spine.notices n" in low
            or "from spine.assignment_states a" in low
            or "from spine.emergency_handoffs h" in low
        ):
            self._rows = []
            return

        if "from spine.cards c" in low and "c.resolve = 'owner_assigned'" in low:
            self._rows = []
            return

        if "from spine.cards c" in low and "c.base = any(%s)" in low:
            tenant_id, bases, mins, *only = params
            matches_legacy_dek = _sql_matches_legacy_empty_dek_person(low)
            cutoff = self._conn.now - timedelta(minutes=mins)
            matched = []
            for card in self._conn.cards:
                if card["tenant_id"] != tenant_id or card["base"] not in bases:
                    continue
                if not (card["created_at"] < cutoff):
                    continue
                if only not in ([], [card["card_id"]]):
                    continue
                card_reps = [
                    r
                    for r in self._conn.reports
                    if r["tenant_id"] == card["tenant_id"]
                    and r["card_id"] == card["card_id"]
                ]
                if (
                    card["base"] == "received"
                    and card.get("overlay", "none") == "none"
                    and card_reps
                    and all(
                        self._has_shredded_report_dek(
                            tenant_id=r["tenant_id"],
                            card_id=r["card_id"],
                            reporter_ref=r["reporter_ref"],
                            matches_legacy_empty_dek=matches_legacy_dek,
                        )
                        for r in card_reps
                    )
                ):
                    continue
                matched.append((card["card_id"], card["base"], card["created_at"]))
            self._rows = matched
            return

        if "from spine.cards" in low and "for no key update" in low:
            self._rows = [(1,)]
            return

        if low.startswith("insert into spine.escalation_tasks"):
            tenant_id, card_id, kind = params
            tid = str(uuid.uuid4())
            self._conn.escalation_tasks.append(
                {
                    "task_id": tid,
                    "tenant_id": tenant_id,
                    "card_id": card_id,
                    "kind": kind,
                    "resolved_at": None,
                }
            )
            self._rows = [(tid,)]
            return

        if low.startswith("update spine.cards set stale_pending = true"):
            tenant_id, card_id = params
            for card in self._conn.cards:
                if card["tenant_id"] == tenant_id and card["card_id"] == card_id:
                    card["stale_pending"] = True
            self._rows = []
            return

        # shred_envelope coordinate lookup
        if low.startswith("select person_ref, card_id from spine.dek_registry"):
            tenant_id, dek_id = params
            matched = [
                (d["person_ref"], d["card_id"])
                for d in self._conn.deks
                if d["tenant_id"] == tenant_id and d["dek_id"] == dek_id
            ]
            self._rows = matched[:1]
            return

        # shred_envelope slice lookup
        if low.startswith("select dek_id, data_class from spine.dek_registry"):
            if len(params) == 3:
                tenant_id, person_ref, card_id = params
                matches_empty_sentinel = False
                sentinel = None
            elif len(params) == 4:
                tenant_id, person_ref, sentinel, card_id = params
                matches_empty_sentinel = (
                    "person_ref = ''" in low
                    or "nullif(person_ref, '') is null" in low
                )
            else:
                raise AssertionError(f"unexpected slice lookup params: {params!r}")

            rows = []
            for d in self._conn.deks:
                if d["tenant_id"] != tenant_id or d["card_id"] != card_id:
                    continue
                if d["person_ref"] == person_ref:
                    rows.append((d["dek_id"], d["data_class"]))
                elif (
                    matches_empty_sentinel
                    and sentinel == "anonymous"
                    and d["person_ref"] == ""
                ):
                    rows.append((d["dek_id"], d["data_class"]))
            rows.sort(key=lambda r: r[1])
            self._rows = rows
            return

        # shred_envelope #3198 / #3266 legal-hold, retention-clock & mandatory hold guard reads
        if (
            low.startswith("select base, overlay from spine.cards")
            or low.startswith("select report_id from spine.reports")
            or low.startswith("select hold_id, scope from spine.legal_holds")
            or "from spine.retention_clocks" in low
            or "from spine.appeals" in low
            or "from spine.intake_overflow" in low
            or "from spine.staging_quarantine" in low
            or "correction.issued" in low
            or "from spine.notices" in low
        ):
            self._rows = []
            return

        # scrub spine.reports
        if low.startswith("update spine.reports set content_text = ''"):
            count = 0
            for rep in self._conn.reports:
                if _scrub_matches_row(
                    sql,
                    col="reporter_ref",
                    row_tenant=rep["tenant_id"],
                    row_card=rep["card_id"],
                    row_ref=rep["reporter_ref"],
                    params=params,
                ):
                    rep["content_text"] = ""
                    count += 1
            self.rowcount = count
            self._rows = []
            return

        # scrub spine.ai_prose
        if low.startswith("update spine.ai_prose set prose = '{}'::jsonb"):
            count = 0
            for prose in self._conn.ai_prose:
                if _scrub_matches_row(
                    sql,
                    col="person_ref",
                    row_tenant=prose["tenant_id"],
                    row_card=prose["card_id"],
                    row_ref=prose["person_ref"],
                    params=params,
                ):
                    prose["prose"] = {}
                    count += 1
            self.rowcount = count
            self._rows = []
            return

        # mark DEKs shredded
        if low.startswith("update spine.dek_registry set wrapped_dek = %s"):
            wrapped, tenant_id, dek_ids = params
            target = set(dek_ids)
            count = 0
            for d in self._conn.deks:
                if d["tenant_id"] == tenant_id and d["dek_id"] in target:
                    d["wrapped_dek"] = bytes(wrapped)
                    d["shredded_at"] = FIXED_NOW
                    count += 1
            self.rowcount = count
            self._rows = []
            return

        raise AssertionError(f"unexpected SQL in zero-DB envelope fake: {low}")

    def _has_shredded_report_dek(
        self,
        *,
        tenant_id: str,
        card_id: str,
        reporter_ref: str | None,
        matches_legacy_empty_dek: bool,
    ) -> bool:
        canonical = reporter_ref or "anonymous"
        for d in self._conn.deks:
            if (
                d["tenant_id"] != tenant_id
                or d["card_id"] != card_id
                or d["data_class"] != "report_content"
                or d["shredded_at"] is None
            ):
                continue
            if d["person_ref"] == canonical:
                return True
            if (
                matches_legacy_empty_dek
                and canonical == "anonymous"
                and d["person_ref"] == ""
            ):
                return True
        return False

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class EnvelopeEmptyRefOfflineContract(unittest.TestCase):
    """Zero-DB red-first witness for #2500 empty-string sentinel parity."""

    def test_mixed_anonymous_card_erases_empty_string_reports_and_ai_prose(self):
        """Harm 1: shredding 'anonymous' on a card with NULL + '' + 'anonymous'
        must NEVER return success while leaving '' plaintext behind."""
        conn = _InMemoryEnvelopeConn()
        card_id = str(uuid.uuid4())

        for label, ref in (
            ("null", None),
            ("empty", ""),
            ("literal", "anonymous"),
            ("named", PERSON_NAMED),
            ("ws", WHITESPACE_REF),
        ):
            conn.reports.append(
                {
                    "id": label,
                    "tenant_id": T1,
                    "card_id": card_id,
                    "reporter_ref": ref,
                    "content_text": f"Sensitive report text for {label}.",
                }
            )
            conn.ai_prose.append(
                {
                    "id": label,
                    "tenant_id": T1,
                    "card_id": card_id,
                    "person_ref": ref,
                    "prose": {"rationale": f"Paraphrase for {label}."},
                }
            )

        anon_rep_dek, _ = ensure_envelope(
            conn,
            tenant_id=T1,
            person_ref="anonymous",
            data_class="report_content",
            card_id=card_id,
        )
        anon_prose_dek, _ = ensure_envelope(
            conn,
            tenant_id=T1,
            person_ref="anonymous",
            data_class="ai_prose",
            card_id=card_id,
        )
        named_rep_dek, _ = ensure_envelope(
            conn,
            tenant_id=T1,
            person_ref=PERSON_NAMED,
            data_class="report_content",
            card_id=card_id,
        )
        ws_rep_dek, _ = ensure_envelope(
            conn,
            tenant_id=T1,
            person_ref=WHITESPACE_REF,
            data_class="report_content",
            card_id=card_id,
        )

        shred_envelope(conn, tenant_id=T1, dek_id=anon_rep_dek)

        reports_by_id = {r["id"]: r["content_text"] for r in conn.reports}
        prose_by_id = {p["id"]: p["prose"] for p in conn.ai_prose}

        for erased in ("null", "empty", "literal"):
            self.assertEqual(
                reports_by_id[erased],
                "",
                f"plaintext spine.reports survived shred_envelope for {erased!r}",
            )
            self.assertEqual(
                prose_by_id[erased],
                {},
                f"plaintext spine.ai_prose survived shred_envelope for {erased!r}",
            )

        # Named and whitespace-only slices stay 100% untouched.
        self.assertEqual(reports_by_id["named"], "Sensitive report text for named.")
        self.assertEqual(prose_by_id["named"], {"rationale": "Paraphrase for named."})
        self.assertEqual(reports_by_id["ws"], "Sensitive report text for ws.")
        self.assertEqual(prose_by_id["ws"], {"rationale": "Paraphrase for ws."})

        deks_by_id = {d["dek_id"]: d for d in conn.deks}
        self.assertEqual(deks_by_id[anon_rep_dek]["wrapped_dek"], b"")
        self.assertIsNotNone(deks_by_id[anon_rep_dek]["shredded_at"])
        self.assertEqual(deks_by_id[anon_prose_dek]["wrapped_dek"], b"")
        self.assertIsNotNone(deks_by_id[anon_prose_dek]["shredded_at"])
        self.assertIsNone(deks_by_id[named_rep_dek]["shredded_at"])
        self.assertIsNone(deks_by_id[ws_rep_dek]["shredded_at"])

    def test_sole_empty_string_ref_shreds_without_value_error(self):
        """Harm 2: a card whose ONLY anonymous row has reporter_ref/person_ref = ''
        under an 'anonymous' DEK must shred cleanly (forward & reverse) instead
        of raising ValueError."""
        for direction in ("report_content", "ai_prose"):
            with self.subTest(direction=direction):
                conn = _InMemoryEnvelopeConn()
                card_id = str(uuid.uuid4())
                conn.reports.append(
                    {
                        "tenant_id": T1,
                        "card_id": card_id,
                        "reporter_ref": "",
                        "content_text": "Sole empty-ref report plaintext.",
                    }
                )
                conn.ai_prose.append(
                    {
                        "tenant_id": T1,
                        "card_id": card_id,
                        "person_ref": "",
                        "prose": {"rationale": "Sole empty-ref paraphrase."},
                    }
                )
                rep_dek, _ = ensure_envelope(
                    conn,
                    tenant_id=T1,
                    person_ref="anonymous",
                    data_class="report_content",
                    card_id=card_id,
                )
                prose_dek, _ = ensure_envelope(
                    conn,
                    tenant_id=T1,
                    person_ref="anonymous",
                    data_class="ai_prose",
                    card_id=card_id,
                )

                target = rep_dek if direction == "report_content" else prose_dek
                shred_envelope(conn, tenant_id=T1, dek_id=target)

                self.assertEqual(conn.reports[0]["content_text"], "")
                self.assertEqual(conn.ai_prose[0]["prose"], {})
                for d in conn.deks:
                    self.assertEqual(d["wrapped_dek"], b"")
                    self.assertIsNotNone(d["shredded_at"])

    def test_ensure_envelope_empty_ref_and_legacy_empty_dek_stay_unified(self):
        """Calling ensure_envelope(..., person_ref='') must canonicalize to
        'anonymous', and a pre-existing legacy dek_registry.person_ref = '' row
        must still shred together with sibling 'anonymous' envelopes."""
        # Part A: ensure_envelope('', ...) canonicalizes to 'anonymous'
        conn = _InMemoryEnvelopeConn()
        card_a = str(uuid.uuid4())
        dek_empty, salt_empty = ensure_envelope(
            conn,
            tenant_id=T1,
            person_ref="",
            data_class="report_content",
            card_id=card_a,
        )
        dek_anon, salt_anon = ensure_envelope(
            conn,
            tenant_id=T1,
            person_ref="anonymous",
            data_class="report_content",
            card_id=card_a,
        )
        self.assertEqual(dek_empty, dek_anon)
        self.assertEqual(salt_empty, salt_anon)
        self.assertEqual(conn.deks[0]["person_ref"], "anonymous")

        # Part B: legacy pre-existing dek_registry.person_ref = '' row alongside
        # an 'anonymous' ai_prose row — shredding EITHER dek_id shreds BOTH.
        for start_from in ("legacy_empty_dek", "anonymous_prose_dek"):
            with self.subTest(start_from=start_from):
                conn_b = _InMemoryEnvelopeConn()
                card_b = str(uuid.uuid4())
                legacy_dek = str(uuid.uuid4())
                conn_b.deks.append(
                    {
                        "dek_id": legacy_dek,
                        "tenant_id": T1,
                        "person_ref": "",
                        "data_class": "report_content",
                        "card_id": card_b,
                        "wrapped_dek": b"\xaa" * 32,
                        "salt_commitment": b"\xbb" * 32,
                        "shredded_at": None,
                    }
                )
                prose_dek, _ = ensure_envelope(
                    conn_b,
                    tenant_id=T1,
                    person_ref="anonymous",
                    data_class="ai_prose",
                    card_id=card_b,
                )
                conn_b.reports.append(
                    {
                        "tenant_id": T1,
                        "card_id": card_b,
                        "reporter_ref": "",
                        "content_text": "Legacy empty-dek report body.",
                    }
                )
                conn_b.ai_prose.append(
                    {
                        "tenant_id": T1,
                        "card_id": card_b,
                        "person_ref": "",
                        "prose": {"rationale": "Legacy empty-dek prose body."},
                    }
                )

                target = legacy_dek if start_from == "legacy_empty_dek" else prose_dek
                shred_envelope(conn_b, tenant_id=T1, dek_id=target)

                self.assertEqual(conn_b.reports[0]["content_text"], "")
                self.assertEqual(conn_b.ai_prose[0]["prose"], {})
                for d in conn_b.deks:
                    self.assertEqual(
                        d["wrapped_dek"],
                        b"",
                        f"unshredded DEK left behind for person_ref={d['person_ref']!r}",
                    )
                    self.assertIsNotNone(d["shredded_at"])

    def test_named_and_whitespace_isolation_and_ghost_refusal(self):
        """Sentinel split integrity: shredding a named ref never touches NULL/''/
        'anonymous', and an orphan 'anonymous' DEK with only named/whitespace
        rows still refuses with ValueError and rolls back."""
        # 1. Shredding named reporter leaves NULL, '', 'anonymous' untouched.
        conn = _InMemoryEnvelopeConn()
        card_id = str(uuid.uuid4())
        for label, ref in (
            ("null", None),
            ("empty", ""),
            ("literal", "anonymous"),
            ("named", PERSON_NAMED),
        ):
            conn.reports.append(
                {
                    "id": label,
                    "tenant_id": T1,
                    "card_id": card_id,
                    "reporter_ref": ref,
                    "content_text": f"Keep or erase: {label}",
                }
            )
            conn.ai_prose.append(
                {
                    "id": label,
                    "tenant_id": T1,
                    "card_id": card_id,
                    "person_ref": ref,
                    "prose": {"rationale": f"Prose: {label}"},
                }
            )
        named_dek, _ = ensure_envelope(
            conn,
            tenant_id=T1,
            person_ref=PERSON_NAMED,
            data_class="report_content",
            card_id=card_id,
        )
        ensure_envelope(
            conn,
            tenant_id=T1,
            person_ref=PERSON_NAMED,
            data_class="ai_prose",
            card_id=card_id,
        )
        anon_dek, _ = ensure_envelope(
            conn,
            tenant_id=T1,
            person_ref="anonymous",
            data_class="report_content",
            card_id=card_id,
        )

        shred_envelope(conn, tenant_id=T1, dek_id=named_dek)
        by_id = {r["id"]: r["content_text"] for r in conn.reports}
        p_by_id = {p["id"]: p["prose"] for p in conn.ai_prose}
        self.assertEqual(by_id["named"], "")
        self.assertEqual(p_by_id["named"], {})
        for untouched in ("null", "empty", "literal"):
            self.assertEqual(by_id[untouched], f"Keep or erase: {untouched}")
            self.assertEqual(p_by_id[untouched], {"rationale": f"Prose: {untouched}"})
        anon_row = next(d for d in conn.deks if d["dek_id"] == anon_dek)
        self.assertIsNone(anon_row["shredded_at"])

        # 2. Ghost 'anonymous' DEK on a card with ONLY named + whitespace rows refuses.
        conn_ghost = _InMemoryEnvelopeConn()
        ghost_card = str(uuid.uuid4())
        conn_ghost.reports.extend(
            [
                {
                    "tenant_id": T1,
                    "card_id": ghost_card,
                    "reporter_ref": PERSON_NAMED,
                    "content_text": "Named content.",
                },
                {
                    "tenant_id": T1,
                    "card_id": ghost_card,
                    "reporter_ref": WHITESPACE_REF,
                    "content_text": "Whitespace-ref content.",
                },
            ]
        )
        ghost_dek, ghost_salt = ensure_envelope(
            conn_ghost,
            tenant_id=T1,
            person_ref="anonymous",
            data_class="report_content",
            card_id=ghost_card,
        )
        with self.assertRaises(ValueError) as caught:
            shred_envelope(conn_ghost, tenant_id=T1, dek_id=ghost_dek)
        self.assertIn("erased no content", str(caught.exception))
        self.assertEqual(conn_ghost.reports[0]["content_text"], "Named content.")
        self.assertEqual(conn_ghost.reports[1]["content_text"], "Whitespace-ref content.")
        self.assertEqual(conn_ghost.deks[0]["wrapped_dek"], ghost_salt)
        self.assertIsNone(conn_ghost.deks[0]["shredded_at"])

    def test_content_of_class_keeps_identical_sentinel_rule_across_classes(self):
        """Both report_content and ai_prose must apply the exact same sentinel
        rule covering literal 'anonymous', NULL, and empty string ''."""
        report_where = " ".join(
            envelope._CONTENT_OF_CLASS["report_content"].split()
        ).split("WHERE ", 1)[1]
        prose_where = " ".join(
            envelope._CONTENT_OF_CLASS["ai_prose"].split()
        ).split("WHERE ", 1)[1]
        self.assertEqual(
            report_where.replace("reporter_ref", "<person_col>"),
            prose_where.replace("person_ref", "<person_col>"),
        )
        self.assertIn("reporter_ref = ''", report_where)
        self.assertIn("person_ref = ''", prose_where)

    def test_runs_slice_already_shredded_and_record_step_honor_legacy_empty_dek(self):
        """Finding 1 [P0]: after shredding a legacy dek_registry.person_ref = ''
        row in place, runs._slice_already_shredded must return True for '',
        None, and 'anonymous', and record_step must withhold instead of minting
        a live ai_prose DEK and writing plaintext prose."""
        conn = _InMemoryEnvelopeConn()
        card_id = str(uuid.uuid4())
        rep_empty = str(uuid.uuid4())
        rep_named = str(uuid.uuid4())
        legacy_dek = str(uuid.uuid4())

        conn.reports.extend(
            [
                {
                    "report_id": rep_empty,
                    "tenant_id": T1,
                    "card_id": card_id,
                    "reporter_ref": "",
                    "content_text": "Erased empty-ref report.",
                },
                {
                    "report_id": rep_named,
                    "tenant_id": T1,
                    "card_id": card_id,
                    "reporter_ref": PERSON_NAMED,
                    "content_text": "Live named report on same card.",
                },
            ]
        )
        conn.deks.append(
            {
                "dek_id": legacy_dek,
                "tenant_id": T1,
                "person_ref": "",
                "data_class": "report_content",
                "card_id": card_id,
                "wrapped_dek": b"\x11" * 32,
                "salt_commitment": b"\x22" * 32,
                "shredded_at": None,
            }
        )

        # Shred the legacy person_ref='' DEK in place.
        shred_envelope(conn, tenant_id=T1, dek_id=legacy_dek)

        for ref in ("", None, "anonymous"):
            self.assertTrue(
                R._slice_already_shredded(conn, T1, ref, card_id),
                f"_slice_already_shredded missed shredded legacy '' DEK for {ref!r}",
            )
        self.assertFalse(
            R._slice_already_shredded(conn, T1, PERSON_NAMED, card_id),
            "shredded legacy '' DEK must not mark named person shredded",
        )
        self.assertFalse(
            R._slice_already_shredded(conn, T1, WHITESPACE_REF, card_id),
            "shredded legacy '' DEK must not mark whitespace ref shredded",
        )

        claim = C.U1Relevance(
            rationale="Paraphrase of erased empty-ref words.",
            confidence=0.9,
            campus_relevant=True,
            emergency_like=False,
            person_implicating=False,
        )
        R.record_step(
            conn,
            tenant_id=T1,
            card_id=card_id,
            step="u1",
            model_id="m-fictional",
            model_version="v1",
            prompt="prompt-empty-erased",
            input_refs=[f"report:{rep_empty}"],
            source_refs=[f"report:{rep_empty}"],
            response=claim,
        )
        self.assertEqual(
            conn.ai_prose,
            [],
            "record_step wrote plaintext spine.ai_prose after legacy '' DEK shred",
        )
        self.assertEqual(
            [d for d in conn.deks if d["data_class"] == "ai_prose"],
            [],
            "record_step minted a fresh live ai_prose DEK after legacy '' DEK shred",
        )
        self.assertNotIn("_prose_commitment", conn.ai_runs[-1]["output"])
        self.assertIn("rationale", conn.ai_runs[-1]["output"]["_prose_withheld"])

        # Control: PERSON_NAMED on the same card still stores prose cleanly.
        R.record_step(
            conn,
            tenant_id=T1,
            card_id=card_id,
            step="u1",
            model_id="m-fictional",
            model_version="v1",
            prompt="prompt-named-live",
            input_refs=[f"report:{rep_named}"],
            source_refs=[f"report:{rep_named}"],
            response=claim,
        )
        self.assertEqual(len(conn.ai_prose), 1)
        self.assertEqual(conn.ai_prose[0]["person_ref"], PERSON_NAMED)

    def test_ensure_envelope_refuses_legacy_shredded_resurrection_and_reuses_live_legacy_dek(
        self,
    ):
        """Finding 2 [P0]: ensure_envelope must (2A) refuse to resurrect over a
        shredded legacy person_ref='' row and (2B) reuse an existing live legacy
        person_ref='' row instead of minting a duplicate live 'anonymous' DEK."""
        # (2A) Resurrection refusal over shredded legacy '' row
        conn_shred = _InMemoryEnvelopeConn()
        c_shred = str(uuid.uuid4())
        shredded_legacy_dek = str(uuid.uuid4())
        conn_shred.deks.append(
            {
                "dek_id": shredded_legacy_dek,
                "tenant_id": T1,
                "person_ref": "",
                "data_class": "report_content",
                "card_id": c_shred,
                "wrapped_dek": b"",
                "salt_commitment": b"\x33" * 32,
                "shredded_at": FIXED_NOW,
            }
        )
        for caller_ref in ("", "anonymous"):
            with self.subTest(resurrect_caller=caller_ref):
                with self.assertRaises(ValueError) as caught:
                    ensure_envelope(
                        conn_shred,
                        tenant_id=T1,
                        person_ref=caller_ref,
                        data_class="report_content",
                        card_id=c_shred,
                    )
                self.assertIn("already shredded", str(caught.exception))
        self.assertEqual(
            len(conn_shred.deks),
            1,
            "ensure_envelope resurrected a fresh live DEK over a shredded legacy '' row",
        )

        # (2B) Reuse existing LIVE legacy '' row (D-022.3: never mint a duplicate)
        conn_live = _InMemoryEnvelopeConn()
        c_live = str(uuid.uuid4())
        live_legacy_dek = str(uuid.uuid4())
        live_legacy_salt = b"\x55" * 32
        conn_live.deks.append(
            {
                "dek_id": live_legacy_dek,
                "tenant_id": T1,
                "person_ref": "",
                "data_class": "report_content",
                "card_id": c_live,
                "wrapped_dek": live_legacy_salt,
                "salt_commitment": b"\x66" * 32,
                "shredded_at": None,
            }
        )
        for caller_ref in ("", "anonymous"):
            with self.subTest(reuse_caller=caller_ref):
                got_dek, got_salt = ensure_envelope(
                    conn_live,
                    tenant_id=T1,
                    person_ref=caller_ref,
                    data_class="report_content",
                    card_id=c_live,
                )
                self.assertEqual(
                    got_dek,
                    live_legacy_dek,
                    "ensure_envelope minted a duplicate live DEK instead of reusing legacy '' DEK",
                )
                self.assertEqual(got_salt, live_legacy_salt)
        self.assertEqual(len(conn_live.deks), 1)

        # (2C) Shredded legacy '' beats a live 'anonymous' row if both exist
        conn_both = _InMemoryEnvelopeConn()
        c_both = str(uuid.uuid4())
        conn_both.deks.extend(
            [
                {
                    "dek_id": str(uuid.uuid4()),
                    "tenant_id": T1,
                    "person_ref": "anonymous",
                    "data_class": "report_content",
                    "card_id": c_both,
                    "wrapped_dek": b"\x77" * 32,
                    "salt_commitment": b"\x88" * 32,
                    "shredded_at": None,
                },
                {
                    "dek_id": str(uuid.uuid4()),
                    "tenant_id": T1,
                    "person_ref": "",
                    "data_class": "report_content",
                    "card_id": c_both,
                    "wrapped_dek": b"",
                    "salt_commitment": b"\x99" * 32,
                    "shredded_at": FIXED_NOW,
                },
            ]
        )
        with self.assertRaises(ValueError):
            ensure_envelope(
                conn_both,
                tenant_id=T1,
                person_ref="anonymous",
                data_class="report_content",
                card_id=c_both,
            )

        # (2D) Isolation: shredded legacy '' does NOT block named or whitespace ref
        named_dek, _ = ensure_envelope(
            conn_shred,
            tenant_id=T1,
            person_ref=PERSON_NAMED,
            data_class="report_content",
            card_id=c_shred,
        )
        self.assertNotEqual(named_dek, shredded_legacy_dek)

    def test_worker_prompts_and_escalation_honor_shredded_legacy_empty_dek(self):
        """Finding 3 [P1]: worker._pending_cards, prompts._reports, and
        escalation.sweep_stale must recognize shredded legacy d.person_ref = ''
        DEKs across NULL, '', and literal 'anonymous' reports."""
        conn = _InMemoryEnvelopeConn()
        conn.now = FIXED_NOW
        old_created = FIXED_NOW - timedelta(minutes=300)

        card_empty = str(uuid.uuid4())
        card_null = str(uuid.uuid4())
        card_lit = str(uuid.uuid4())
        card_live = str(uuid.uuid4())

        for idx, cid in enumerate((card_empty, card_null, card_lit, card_live)):
            conn.cards.append(
                {
                    "tenant_id": T1,
                    "card_id": cid,
                    "base": "received",
                    "overlay": "none",
                    "created_at": old_created + timedelta(minutes=idx),
                    "stale_pending": False,
                }
            )

        rep_empty = str(uuid.uuid4())
        rep_null = str(uuid.uuid4())
        rep_lit = str(uuid.uuid4())
        rep_live = str(uuid.uuid4())

        # Non-blank content_text proves the DEK filter itself (not blanking) catches them.
        for cid, rid, ref, body in (
            (card_empty, rep_empty, "", "Stale empty-ref words behind shredded legacy DEK."),
            (card_null, rep_null, None, "Stale null-ref words behind shredded legacy DEK."),
            (card_lit, rep_lit, "anonymous", "Stale literal words behind shredded legacy DEK."),
            (card_live, rep_live, "", "Live unshredded empty-ref words."),
        ):
            conn.reports.append(
                {
                    "tenant_id": T1,
                    "card_id": cid,
                    "report_id": rid,
                    "reporter_ref": ref,
                    "content_text": body,
                    "received_at": old_created,
                    "source_channel": "member_web",
                    "verification_tier": "unverified",
                }
            )

        for cid in (card_empty, card_null, card_lit):
            conn.deks.append(
                {
                    "dek_id": str(uuid.uuid4()),
                    "tenant_id": T1,
                    "card_id": cid,
                    "person_ref": "",
                    "data_class": "report_content",
                    "wrapped_dek": b"",
                    "salt_commitment": b"\x44" * 32,
                    "shredded_at": FIXED_NOW,
                }
            )
        conn.deks.append(
            {
                "dek_id": str(uuid.uuid4()),
                "tenant_id": T1,
                "card_id": card_live,
                "person_ref": "",
                "data_class": "report_content",
                "wrapped_dek": b"\x55" * 32,
                "salt_commitment": b"\x66" * 32,
                "shredded_at": None,
            }
        )

        # 1. worker._pending_cards excludes all three shredded legacy '' DEK cards.
        pending = dict(worker._pending_cards(conn, tenant_id=T1, limit=50))
        self.assertEqual(
            pending,
            {card_live: [f"report:{rep_live}"]},
            "worker._pending_cards dispatched a card whose legacy '' DEK is shredded",
        )

        # 2. prompts._reports excludes all three shredded legacy '' DEK cards.
        for cid in (card_empty, card_null, card_lit):
            self.assertEqual(
                P._reports(conn, cid),
                [],
                f"prompts._reports rendered words behind shredded legacy '' DEK ({cid})",
            )
        self.assertEqual(len(P._reports(conn, card_live)), 1)

        # 3. escalation.sweep_stale excludes all three shredded legacy '' DEK cards,
        # while escalating the control live card.
        escalation.sweep_stale(conn, tenant_id=T1, now=FIXED_NOW)
        escalated_cards = {
            t["card_id"]
            for t in conn.escalation_tasks
            if t["kind"] == "card_waiting_received"
        }
        self.assertEqual(
            escalated_cards,
            {card_live},
            "escalation.sweep_stale paged humans for a card with shredded legacy '' DEK",
        )


class EnvelopeEmptyRefLivePgWitness(unittest.TestCase):
    """Live PostgreSQL 18 + spine_app + FORCE RLS witness for issue #2500."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.conn = psycopg.connect(
            make_conninfo(db_util.DSN, options="-c role=spine_app"),
            autocommit=True,
        )
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = current_user"
            )
            who = cur.fetchone()
            assert who == ("spine_app", False, False), f"expected spine_app, got {who}"
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def setUp(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def _q(self, sql: str, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else []

    def _new_card(self) -> str:
        return str(
            self._q(
                "INSERT INTO spine.cards (tenant_id, overlay) "
                "VALUES (%s, 'none') RETURNING card_id",
                T1,
            )[0][0]
        )

    def _attach_report(
        self,
        *,
        card_id: str,
        reporter_ref: str | None,
        content_text: str,
        dek_person_ref: str | None = None,
        create_dek: bool = True,
    ) -> tuple[str, str | None]:
        provenance = {
            "source": "member_web",
            "chain": "direct",
            "time": FIXED_NOW.isoformat(),
        }
        with self.conn.transaction():
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.reports (tenant_id, card_id, "
                    "source_channel, reporter_ref, verification_tier, "
                    "content_text, provenance, intake_priority) VALUES "
                    "(%s, %s::uuid, 'member_web', %s, 'unverified', %s, %s, 'normal') "
                    "RETURNING report_id",
                    (T1, card_id, reporter_ref, content_text, json.dumps(provenance)),
                )
                rep_id = str(cur.fetchone()[0])
            dek_id = None
            if create_dek:
                person_arg = (
                    dek_person_ref
                    if dek_person_ref is not None
                    else (reporter_ref or "anonymous")
                )
                dek_id, _salt = ensure_envelope(
                    self.conn,
                    tenant_id=T1,
                    person_ref=person_arg,
                    data_class="report_content",
                    card_id=card_id,
                )
        return rep_id, dek_id

    def _record_prose(self, *, card_id: str, report_id: str, rationale: str) -> str:
        run_id, _out = record_step(
            self.conn,
            tenant_id=T1,
            card_id=card_id,
            step="u1",
            model_id="claude-haiku-4-5",
            model_version="20251001",
            prompt="fictional 2500 empty-ref witness prompt",
            input_refs=[report_ref(report_id)],
            source_refs=[report_ref(report_id)],
            response=C.U1Relevance(
                rationale=rationale,
                confidence=0.9,
                campus_relevant=True,
                emergency_like=False,
                category_hint=rationale,
                person_implicating=False,
            ),
        )
        return run_id

    def test_sole_empty_string_ref_erases_report_and_ai_prose_without_value_error(
        self,
    ):
        """Harm 2 on live PG18 + spine_app: sole reporter_ref='' + ai_prose.person_ref=''
        under the 'anonymous' slice shreds cleanly from EITHER report_content or
        ai_prose dek_id, and Organ 1 excludes the erased card afterward."""
        for direction in ("report_content", "ai_prose"):
            with self.subTest(direction=direction):
                card_id = self._new_card()
                rep_id, rep_dek = self._attach_report(
                    card_id=card_id,
                    reporter_ref="",
                    content_text="North courtyard gate hinge is broken.",
                )
                run_id = self._record_prose(
                    card_id=card_id,
                    report_id=rep_id,
                    rationale="Paraphrase of broken north courtyard gate hinge.",
                )

                # Confirm verbatim '' stored in both spine.reports and spine.ai_prose,
                # while dek_registry holds both classes under 'anonymous'.
                self.assertEqual(
                    self._q(
                        "SELECT reporter_ref FROM spine.reports "
                        "WHERE tenant_id = %s AND report_id = %s::uuid",
                        T1,
                        rep_id,
                    ),
                    [("",)],
                )
                self.assertEqual(
                    self._q(
                        "SELECT person_ref FROM spine.ai_prose "
                        "WHERE tenant_id = %s AND run_id = %s::uuid",
                        T1,
                        run_id,
                    ),
                    [("",)],
                )
                envelopes = dict(
                    self._q(
                        "SELECT data_class, dek_id::text FROM spine.dek_registry "
                        "WHERE tenant_id = %s AND card_id = %s::uuid "
                        "AND person_ref = 'anonymous'",
                        T1,
                        card_id,
                    )
                )
                self.assertEqual(set(envelopes), {"report_content", "ai_prose"})
                self.assertEqual(envelopes["report_content"], rep_dek)

                # Shred via either class — must NOT raise ValueError.
                shred_envelope(self.conn, tenant_id=T1, dek_id=envelopes[direction])

                self.assertEqual(
                    self._q(
                        "SELECT content_text FROM spine.reports "
                        "WHERE tenant_id = %s AND report_id = %s::uuid",
                        T1,
                        rep_id,
                    ),
                    [("",)],
                )
                self.assertEqual(
                    self._q(
                        "SELECT prose FROM spine.ai_prose "
                        "WHERE tenant_id = %s AND run_id = %s::uuid",
                        T1,
                        run_id,
                    ),
                    [({},)],
                )
                dek_rows = self._q(
                    "SELECT data_class, wrapped_dek, shredded_at "
                    "FROM spine.dek_registry "
                    "WHERE tenant_id = %s AND card_id = %s::uuid "
                    "ORDER BY data_class",
                    T1,
                    card_id,
                )
                self.assertEqual(len(dek_rows), 2)
                for _cls, wrapped, shredded_at in dek_rows:
                    self.assertEqual(bytes(wrapped), b"")
                    self.assertIsNotNone(shredded_at)

                # Organ 1 seams stay aligned: erased card excluded.
                pending_ids = {
                    cid for cid, _refs in worker._pending_cards(self.conn, tenant_id=T1, limit=200)
                }
                self.assertNotIn(card_id, pending_ids)
                self.assertEqual(P._reports(self.conn, card_id), [])

    def test_mixed_anonymous_card_erases_null_empty_and_literal_without_touching_named_or_whitespace(
        self,
    ):
        """Harm 1 on live PG18 + spine_app: shredding 'anonymous' erases NULL, '',
        and literal 'anonymous' across both spine.reports and spine.ai_prose
        without touching named or whitespace-only slices."""
        card_id = self._new_card()
        specs = [
            ("null", None, "Basement light bulb out (null ref)."),
            ("empty", "", "Basement ramp rail loose (empty ref)."),
            ("literal", "anonymous", "Basement door latch sticking (literal ref)."),
            ("named", PERSON_NAMED, "Basement floor tile chipped (named ref)."),
            ("ws", WHITESPACE_REF, "Basement sign crooked (whitespace ref)."),
        ]
        reps = {}
        runs = {}
        deks = {}
        for label, ref, body in specs:
            rep_id, dek_id = self._attach_report(
                card_id=card_id,
                reporter_ref=ref,
                content_text=body,
            )
            run_id = self._record_prose(
                card_id=card_id,
                report_id=rep_id,
                rationale=f"Paraphrase ({label}): {body}",
            )
            reps[label] = rep_id
            runs[label] = run_id
            deks[label] = dek_id

        # NULL, '', and 'anonymous' share ONE 'anonymous' report_content DEK.
        self.assertEqual(deks["null"], deks["empty"])
        self.assertEqual(deks["null"], deks["literal"])
        self.assertNotEqual(deks["null"], deks["named"])
        self.assertNotEqual(deks["null"], deks["ws"])

        # Shred the 'anonymous' slice ONCE.
        shred_envelope(self.conn, tenant_id=T1, dek_id=deks["null"])

        for erased in ("null", "empty", "literal"):
            self.assertEqual(
                self._q(
                    "SELECT content_text FROM spine.reports "
                    "WHERE tenant_id = %s AND report_id = %s::uuid",
                    T1,
                    reps[erased],
                ),
                [("",)],
                f"live PG18 spine.reports plaintext survived for {erased!r}",
            )
            self.assertEqual(
                self._q(
                    "SELECT prose FROM spine.ai_prose "
                    "WHERE tenant_id = %s AND run_id = %s::uuid",
                    T1,
                    runs[erased],
                ),
                [({},)],
                f"live PG18 spine.ai_prose plaintext survived for {erased!r}",
            )

        # Named and whitespace-only slices remain 100% intact.
        for kept, expected_text in (
            ("named", "Basement floor tile chipped (named ref)."),
            ("ws", "Basement sign crooked (whitespace ref)."),
        ):
            self.assertEqual(
                self._q(
                    "SELECT content_text FROM spine.reports "
                    "WHERE tenant_id = %s AND report_id = %s::uuid",
                    T1,
                    reps[kept],
                ),
                [(expected_text,)],
            )
            self.assertEqual(
                self._q(
                    "SELECT prose->>'rationale' FROM spine.ai_prose "
                    "WHERE tenant_id = %s AND run_id = %s::uuid",
                    T1,
                    runs[kept],
                ),
                [(f"Paraphrase ({kept}): {expected_text}",)],
            )
            self.assertEqual(
                self._q(
                    "SELECT count(*) FROM spine.dek_registry "
                    "WHERE tenant_id = %s AND card_id = %s::uuid "
                    "AND person_ref = %s AND shredded_at IS NULL",
                    T1,
                    card_id,
                    PERSON_NAMED if kept == "named" else WHITESPACE_REF,
                ),
                [(2,)],
            )

        # Mirror: shredding a named reporter on a card with NULL/''/'anonymous'
        # leaves all three anonymous forms 100% untouched.
        card_mirror = self._new_card()
        m_reps = {}
        m_runs = {}
        m_deks = {}
        for label, ref, body in specs[:4]:
            rep_id, dek_id = self._attach_report(
                card_id=card_mirror,
                reporter_ref=ref,
                content_text=body,
            )
            run_id = self._record_prose(
                card_id=card_mirror,
                report_id=rep_id,
                rationale=f"Mirror ({label}): {body}",
            )
            m_reps[label] = rep_id
            m_runs[label] = run_id
            m_deks[label] = dek_id

        shred_envelope(self.conn, tenant_id=T1, dek_id=m_deks["named"])

        self.assertEqual(
            self._q(
                "SELECT content_text FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                T1,
                m_reps["named"],
            ),
            [("",)],
        )
        self.assertEqual(
            self._q(
                "SELECT prose FROM spine.ai_prose "
                "WHERE tenant_id = %s AND run_id = %s::uuid",
                T1,
                m_runs["named"],
            ),
            [({},)],
        )
        for label, _ref, body in specs[:3]:
            self.assertEqual(
                self._q(
                    "SELECT content_text FROM spine.reports "
                    "WHERE tenant_id = %s AND report_id = %s::uuid",
                    T1,
                    m_reps[label],
                ),
                [(body,)],
            )
            self.assertEqual(
                self._q(
                    "SELECT prose->>'rationale' FROM spine.ai_prose "
                    "WHERE tenant_id = %s AND run_id = %s::uuid",
                    T1,
                    m_runs[label],
                ),
                [(f"Mirror ({label}): {body}",)],
            )

    def test_ensure_envelope_empty_person_ref_and_legacy_empty_dek_slice_shred_atomically(
        self,
    ):
        """ensure_envelope(person_ref='') canonicalizes to 'anonymous', AND a
        pre-existing legacy dek_registry.person_ref = '' row shreds atomically
        with sibling 'anonymous' envelopes from either dek_id."""
        # (a) ensure_envelope(..., person_ref="") canonicalizes to 'anonymous'
        card_a = self._new_card()
        dek_empty, salt_empty = ensure_envelope(
            self.conn,
            tenant_id=T1,
            person_ref="",
            data_class="report_content",
            card_id=card_a,
        )
        dek_anon, salt_anon = ensure_envelope(
            self.conn,
            tenant_id=T1,
            person_ref="anonymous",
            data_class="report_content",
            card_id=card_a,
        )
        self.assertEqual(dek_empty, dek_anon)
        self.assertEqual(salt_empty, salt_anon)
        self.assertEqual(
            self._q(
                "SELECT person_ref FROM spine.dek_registry "
                "WHERE tenant_id = %s AND dek_id = %s::uuid",
                T1,
                dek_empty,
            ),
            [("anonymous",)],
        )

        # (b) Legacy raw SQL dek_registry(person_ref='') + record_step's
        # dek_registry(person_ref='anonymous', data_class='ai_prose')
        for start_from in ("legacy_empty_dek", "anonymous_prose_dek"):
            with self.subTest(start_from=start_from):
                card_b = self._new_card()
                rep_id, _ = self._attach_report(
                    card_id=card_b,
                    reporter_ref="",
                    content_text="Legacy empty DEK report content.",
                    create_dek=False,
                )
                legacy_dek = str(
                    self._q(
                        "INSERT INTO spine.dek_registry (tenant_id, person_ref, "
                        "data_class, card_id, wrapped_dek, salt_commitment) "
                        "VALUES (%s, '', 'report_content', %s::uuid, %s, %s) "
                        "RETURNING dek_id",
                        T1,
                        card_b,
                        b"\x11" * 32,
                        b"\x22" * 32,
                    )[0][0]
                )
                run_id = self._record_prose(
                    card_id=card_b,
                    report_id=rep_id,
                    rationale="Legacy empty DEK ai_prose content.",
                )
                prose_dek = str(
                    self._q(
                        "SELECT dek_id FROM spine.dek_registry "
                        "WHERE tenant_id = %s AND card_id = %s::uuid "
                        "AND data_class = 'ai_prose' AND person_ref = 'anonymous'",
                        T1,
                        card_b,
                    )[0][0]
                )

                target = legacy_dek if start_from == "legacy_empty_dek" else prose_dek
                shred_envelope(self.conn, tenant_id=T1, dek_id=target)

                self.assertEqual(
                    self._q(
                        "SELECT content_text FROM spine.reports "
                        "WHERE tenant_id = %s AND report_id = %s::uuid",
                        T1,
                        rep_id,
                    ),
                    [("",)],
                )
                self.assertEqual(
                    self._q(
                        "SELECT prose FROM spine.ai_prose "
                        "WHERE tenant_id = %s AND run_id = %s::uuid",
                        T1,
                        run_id,
                    ),
                    [({},)],
                )
                remaining = self._q(
                    "SELECT dek_id, person_ref, wrapped_dek, shredded_at "
                    "FROM spine.dek_registry "
                    "WHERE tenant_id = %s AND card_id = %s::uuid",
                    T1,
                    card_b,
                )
                self.assertEqual(len(remaining), 2)
                for _did, _pref, wrapped, shredded_at in remaining:
                    self.assertEqual(bytes(wrapped), b"")
                    self.assertIsNotNone(shredded_at)

    def test_anonymous_ghost_dek_still_refuses_and_rolls_back_when_no_null_empty_or_literal_row(
        self,
    ):
        """An orphan 'anonymous' DEK on a card carrying ONLY named and
        whitespace-ref rows must refuse with ValueError and mutate nothing."""
        card_id = self._new_card()
        rep_named, _ = self._attach_report(
            card_id=card_id,
            reporter_ref=PERSON_NAMED,
            content_text="Named report on ghost card.",
        )
        rep_ws, _ = self._attach_report(
            card_id=card_id,
            reporter_ref=WHITESPACE_REF,
            content_text="Whitespace report on ghost card.",
        )
        ghost_dek, ghost_salt = ensure_envelope(
            self.conn,
            tenant_id=T1,
            person_ref="anonymous",
            data_class="report_content",
            card_id=card_id,
        )

        with self.assertRaises(ValueError) as caught:
            shred_envelope(self.conn, tenant_id=T1, dek_id=ghost_dek)
        self.assertIn("erased no content", str(caught.exception))

        self.assertEqual(
            self._q(
                "SELECT content_text FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                T1,
                rep_named,
            ),
            [("Named report on ghost card.",)],
        )
        self.assertEqual(
            self._q(
                "SELECT content_text FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                T1,
                rep_ws,
            ),
            [("Whitespace report on ghost card.",)],
        )
        dek_after = self._q(
            "SELECT wrapped_dek, shredded_at FROM spine.dek_registry "
            "WHERE tenant_id = %s AND dek_id = %s::uuid",
            T1,
            ghost_dek,
        )[0]
        self.assertEqual(bytes(dek_after[0]), ghost_salt)
        self.assertIsNone(dek_after[1])

    def test_runs_record_step_withholds_after_legacy_empty_dek_shred(self):
        """Finding 1 [P0] on live PG18 + spine_app: shredding a legacy
        dek_registry.person_ref = '' row in place causes _slice_already_shredded
        to return True and record_step to withhold instead of minting a live
        ai_prose DEK + plaintext spine.ai_prose row."""
        card_id = self._new_card()
        rep_empty, _ = self._attach_report(
            card_id=card_id,
            reporter_ref="",
            content_text="Legacy empty-DEK report erased before understanding.",
            create_dek=False,
        )
        legacy_dek = str(
            self._q(
                "INSERT INTO spine.dek_registry (tenant_id, person_ref, "
                "data_class, card_id, wrapped_dek, salt_commitment) "
                "VALUES (%s, '', 'report_content', %s::uuid, %s, %s) "
                "RETURNING dek_id",
                T1,
                card_id,
                b"\x11" * 32,
                b"\x22" * 32,
            )[0][0]
        )

        # Shred the legacy person_ref='' row in place.
        shred_envelope(self.conn, tenant_id=T1, dek_id=legacy_dek)

        for ref in ("", None, "anonymous"):
            self.assertTrue(
                R._slice_already_shredded(self.conn, T1, ref, card_id),
                f"live PG18 _slice_already_shredded missed shredded legacy '' DEK for {ref!r}",
            )
        self.assertFalse(
            R._slice_already_shredded(self.conn, T1, PERSON_NAMED, card_id),
        )

        run_id = self._record_prose(
            card_id=card_id,
            report_id=rep_empty,
            rationale="Paraphrase that must be withheld after legacy '' shred.",
        )
        self.assertEqual(
            self._q(
                "SELECT count(*) FROM spine.ai_prose "
                "WHERE tenant_id = %s AND run_id = %s::uuid",
                T1,
                run_id,
            ),
            [(0,)],
            "live PG18 record_step wrote spine.ai_prose after legacy '' DEK shred",
        )
        self.assertEqual(
            self._q(
                "SELECT count(*) FROM spine.dek_registry "
                "WHERE tenant_id = %s AND card_id = %s::uuid "
                "AND data_class = 'ai_prose'",
                T1,
                card_id,
            ),
            [(0,)],
            "live PG18 record_step minted a live ai_prose DEK after legacy '' DEK shred",
        )
        out = self._q(
            "SELECT output FROM spine.ai_runs "
            "WHERE tenant_id = %s AND run_id = %s::uuid",
            T1,
            run_id,
        )[0][0]
        self.assertNotIn("_prose_commitment", out)
        self.assertIn("rationale", out.get("_prose_withheld", []))

        # Control: named reporter on the same card is NOT withheld.
        rep_named, _ = self._attach_report(
            card_id=card_id,
            reporter_ref=PERSON_NAMED,
            content_text="Named report on the same card stays live.",
        )
        named_run = self._record_prose(
            card_id=card_id,
            report_id=rep_named,
            rationale="Named reporter paraphrase stays stored.",
        )
        self.assertEqual(
            self._q(
                "SELECT count(*) FROM spine.ai_prose "
                "WHERE tenant_id = %s AND run_id = %s::uuid",
                T1,
                named_run,
            ),
            [(1,)],
        )

    def test_ensure_envelope_refuses_legacy_shredded_resurrection_and_reuses_live_legacy_dek_pg(
        self,
    ):
        """Finding 2 [P0] on live PG18 + spine_app: ensure_envelope refuses to
        resurrect over a shredded legacy person_ref='' row and reuses an
        existing live legacy person_ref='' row instead of minting a duplicate."""
        # (2A) Resurrection refusal over shredded legacy '' row
        card_shred = self._new_card()
        self._attach_report(
            card_id=card_shred,
            reporter_ref="",
            content_text="Content to be shredded under legacy '' DEK.",
            create_dek=False,
        )
        shred_dek = str(
            self._q(
                "INSERT INTO spine.dek_registry (tenant_id, person_ref, "
                "data_class, card_id, wrapped_dek, salt_commitment) "
                "VALUES (%s, '', 'report_content', %s::uuid, %s, %s) "
                "RETURNING dek_id",
                T1,
                card_shred,
                b"\x12" * 32,
                b"\x23" * 32,
            )[0][0]
        )
        shred_envelope(self.conn, tenant_id=T1, dek_id=shred_dek)

        for ref in ("", "anonymous"):
            with self.subTest(resurrect_ref=ref):
                with self.assertRaises(ValueError) as caught:
                    ensure_envelope(
                        self.conn,
                        tenant_id=T1,
                        person_ref=ref,
                        data_class="report_content",
                        card_id=card_shred,
                    )
                self.assertIn("already shredded", str(caught.exception))
        self.assertEqual(
            self._q(
                "SELECT count(*) FROM spine.dek_registry "
                "WHERE tenant_id = %s AND card_id = %s::uuid "
                "AND data_class = 'report_content'",
                T1,
                card_shred,
            ),
            [(1,)],
            "live PG18 ensure_envelope resurrected a live DEK over shredded legacy '' row",
        )

        # (2B) Reuse existing live legacy '' row (D-022.3)
        card_live = self._new_card()
        legacy_salt = b"\x7a" * 32
        live_legacy_dek = str(
            self._q(
                "INSERT INTO spine.dek_registry (tenant_id, person_ref, "
                "data_class, card_id, wrapped_dek, salt_commitment) "
                "VALUES (%s, '', 'report_content', %s::uuid, %s, %s) "
                "RETURNING dek_id",
                T1,
                card_live,
                legacy_salt,
                b"\x8b" * 32,
            )[0][0]
        )
        for ref in ("", "anonymous"):
            with self.subTest(reuse_ref=ref):
                got_dek, got_salt = ensure_envelope(
                    self.conn,
                    tenant_id=T1,
                    person_ref=ref,
                    data_class="report_content",
                    card_id=card_live,
                )
                self.assertEqual(got_dek, live_legacy_dek)
                self.assertEqual(got_salt, legacy_salt)
        self.assertEqual(
            self._q(
                "SELECT count(*) FROM spine.dek_registry "
                "WHERE tenant_id = %s AND card_id = %s::uuid "
                "AND data_class = 'report_content'",
                T1,
                card_live,
            ),
            [(1,)],
            "live PG18 ensure_envelope created a duplicate live DEK alongside legacy '' row",
        )

        # (2C) Control: named ref on same card still mints its own live DEK
        named_dek, _ = ensure_envelope(
            self.conn,
            tenant_id=T1,
            person_ref=PERSON_NAMED,
            data_class="report_content",
            card_id=card_shred,
        )
        self.assertNotEqual(named_dek, shred_dek)

    def test_worker_prompts_and_escalation_honor_shredded_legacy_empty_dek_pg(self):
        """Finding 3 [P1] on live PG18 + spine_app: worker._pending_cards,
        prompts._reports, and escalation.sweep_stale recognize shredded legacy
        d.person_ref = '' DEKs for both blanked and non-blanked rows."""
        # Card A: real shred_envelope on legacy '' DEK (blanked content_text)
        card_a = self._new_card()
        self._attach_report(
            card_id=card_a,
            reporter_ref="",
            content_text="Legacy empty-ref report to shred.",
            create_dek=False,
        )
        dek_a = str(
            self._q(
                "INSERT INTO spine.dek_registry (tenant_id, person_ref, "
                "data_class, card_id, wrapped_dek, salt_commitment) "
                "VALUES (%s, '', 'report_content', %s::uuid, %s, %s) "
                "RETURNING dek_id",
                T1,
                card_a,
                b"\x14" * 32,
                b"\x24" * 32,
            )[0][0]
        )
        shred_envelope(self.conn, tenant_id=T1, dek_id=dek_a)

        # Card B: NULL reporter with non-blank text behind an already-shredded
        # legacy person_ref='' DEK (proves DEK join itself filters it out).
        card_b = self._new_card()
        self._attach_report(
            card_id=card_b,
            reporter_ref=None,
            content_text="Unblanked words behind shredded legacy '' DEK.",
            create_dek=False,
        )
        self._q(
            "INSERT INTO spine.dek_registry (tenant_id, person_ref, "
            "data_class, card_id, wrapped_dek, salt_commitment, shredded_at) "
            "VALUES (%s, '', 'report_content', %s::uuid, %s, %s, now())",
            T1,
            card_b,
            b"",
            b"\x34" * 32,
        )

        # Card C (control): aged unshredded card with live legacy '' DEK.
        card_c = self._new_card()
        rep_c, _ = self._attach_report(
            card_id=card_c,
            reporter_ref="",
            content_text="Live unshredded report waiting past 240m.",
            create_dek=False,
        )
        self._q(
            "INSERT INTO spine.dek_registry (tenant_id, person_ref, "
            "data_class, card_id, wrapped_dek, salt_commitment) "
            "VALUES (%s, '', 'report_content', %s::uuid, %s, %s)",
            T1,
            card_c,
            b"\x44" * 32,
            b"\x54" * 32,
        )

        # Fixture clock backdate only: 0160 forbids non-superuser created_at mutation.
        with psycopg.connect(db_util.DSN, autocommit=True) as admin:
            with admin.transaction():
                with admin.cursor() as acur:
                    acur.execute("SELECT set_config('app.tenant_id', %s, true)", (T1,))
                    for cid in (card_a, card_b, card_c):
                        acur.execute(
                            "UPDATE spine.cards SET created_at = now() - interval '300 minutes' "
                            "WHERE tenant_id = %s AND card_id = %s::uuid",
                            (T1, cid),
                        )

        # 1. worker._pending_cards excludes Card A and Card B, keeps Card C.
        pending = dict(worker._pending_cards(self.conn, tenant_id=T1, limit=200))
        self.assertNotIn(card_a, pending)
        self.assertNotIn(
            card_b,
            pending,
            "live PG18 worker._pending_cards selected card with shredded legacy '' DEK",
        )
        self.assertEqual(pending.get(card_c), [f"report:{rep_c}"])

        # 2. prompts._reports returns [] for Card A and Card B, 1 block for Card C.
        self.assertEqual(P._reports(self.conn, card_a), [])
        self.assertEqual(
            P._reports(self.conn, card_b),
            [],
            "live PG18 prompts._reports rendered report with shredded legacy '' DEK",
        )
        self.assertEqual(len(P._reports(self.conn, card_c)), 1)

        # 3. escalation.sweep_stale skips Card A and Card B, escalates Card C.
        escalation.sweep_stale(self.conn, tenant_id=T1, now=FIXED_NOW)
        open_tasks = escalation.read_stale_tasks(self.conn, tenant_id=T1)
        waiting_cards = {
            t["card_id"] for t in open_tasks if t["kind"] == "card_waiting_received"
        }
        self.assertNotIn(
            card_a,
            waiting_cards,
            "live PG18 sweep_stale paged humans for shredded legacy '' DEK card A",
        )
        self.assertNotIn(
            card_b,
            waiting_cards,
            "live PG18 sweep_stale paged humans for shredded legacy '' DEK card B",
        )
        self.assertIn(card_c, waiting_cards)


if __name__ == "__main__":
    unittest.main()
