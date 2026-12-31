"""Issue #2371 zero-DB contract witness — shredded reports excluded from Organ 1.

When a member exercises data erasure (`store/envelope.py::shred_envelope`)
BEFORE Organ 1 (Understanding) runs, `shred_envelope` stamps
`spine.dek_registry.shredded_at = now()` on `data_class = 'report_content'`
and blanks `spine.reports.content_text = ''`.

Kill table — failure modes refused by this zero-DB witness:
  1. `worker._pending_cards()` selects cards whose reports are all shredded or
     blanked, or keeps a shredded report's ref in `input_refs` on a mixed card,
     or misses anonymous (`NULL` / `''` / `'anonymous'`) `reporter_ref` slices.
     -> Refused by `PendingCardsShredFilterContract`.
  2. `understand/prompts._reports()` renders blanked or `report_content`-shredded
     reports into `\"\"\"\\n  \\n  \"\"\"` blocks, fails to isolate an unshredded
     sibling report on a mixed card, or `prompts_for()` returns a prompt with no
     unshredded report content instead of refusing before metered LLM dispatch.
     -> Refused by `PromptsShredFilterContract`.
  3. `understand/runs._slice_already_shredded()` queries only `ai_prose` instead
     of `('ai_prose', 'report_content')`, skips `assert_session_tenant`, or
     `record_step()` mints a brand-new unshredded `ai_prose` DEK and stores
     `spine.ai_prose` after `report_content` erasure already completed.
     -> Refused by `RunsPostErasureDekContract`.

Fictional data only (`@example.edu`). No database (`db_util` never imported).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
import pathlib
import re
import sys
import unittest
from unittest import mock
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import escalation  # noqa: E402
from packages.spine import reasons  # noqa: E402
from packages.spine import worker  # noqa: E402
from packages.spine.store import envelope as E  # noqa: E402
from packages.spine.understand import contracts as C  # noqa: E402
from packages.spine.understand import prompts as P  # noqa: E402
from packages.spine.understand import runs as R  # noqa: E402

TENANT_A = "00000000-0000-4000-8000-000000000001"
TENANT_B = "00000000-0000-4000-8000-000000000002"
FIXED_TIME = datetime(2026, 9, 15, 14, 0, tzinfo=timezone.utc)
LATER_TIME = datetime(2026, 9, 15, 14, 5, tzinfo=timezone.utc)

PERSON_A = "member-2371-a@example.edu"
PERSON_B = "member-2371-b@example.edu"


def _norm_sql(sql: str) -> str:
    return " ".join(sql.split())


def _canonical_person(reporter_ref: str | None) -> str:
    return reporter_ref or "anonymous"


def _pg_regex_to_python(pattern: str) -> str:
    """Translate PostgreSQL ARE \\uXXXX / \\UXXXXXXXX escapes into Python regex."""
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


def _sql_content_filter_mode(sql: str) -> str:
    """Distinguish 0107 clause-(1) regexp_replace, PG `~ '\\S'`, and 1-arg btrim."""
    norm = _norm_sql(sql)
    low = norm.lower()
    if (
        "regexp_replace(r.content_text, %s, '', 'g') <> ''" in low
        or "regexp_replace(r.content_text, %s, '', 'g') != ''" in low
    ):
        return "regexp_replace_0107"
    if "r.content_text ~ '\\s'" in low or "content_text ~ '\\s'" in low:
        return "regex"
    if "btrim(r.content_text) <> ''" in low or "btrim(r.content_text) != ''" in low:
        return "btrim_ascii_space"
    if "r.content_text <> ''" in low or "r.content_text != ''" in low:
        return "non_empty"
    return "none"


def _passes_content_filter(
    text: str | None, mode: str, *, pattern: str | None = None
) -> bool:
    val = text or ""
    if mode == "regexp_replace_0107":
        if pattern is None:
            return False
        return re.sub(_pg_regex_to_python(pattern), "", val) != ""
    if mode == "regex":
        return bool(re.search(r"\S", val))
    if mode == "btrim_ascii_space":
        # PostgreSQL 1-arg btrim() strips ONLY ASCII space 0x20, leaving
        # \n, \t, \r, \u00a0 untouched.
        return val.strip(" ") != ""
    if mode == "non_empty":
        return val != ""
    return True


def _sql_filters_shredded_report_dek(sql: str) -> bool:
    norm = _norm_sql(sql).lower()
    return (
        "not exists" in norm
        and "spine.dek_registry" in norm
        and "report_content" in norm
        and "shredded_at is not null" in norm
        and "person_ref" in norm
        and "anonymous" in norm
        and "tenant_id" in norm
        and "card_id" in norm
    )


class _FakeTransaction:
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


class _InMemorySpineConn:
    """Minimal in-memory fake enforcing the SQL predicates emitted by the code.

    Crucially, filters are applied ONLY when the SQL string actually asks for
    them — so pre-fix queries that omit the blank-content or shredded-DEK
    clauses genuinely return the buggy rows and fail the assertions.
    """

    def __init__(self, *, session_tenant: str | None):
        self.session_tenant = session_tenant
        self.cards: list[dict] = []
        self.reports: list[dict] = []
        self.deks: list[dict] = []
        self.ai_runs: list[dict] = []
        self.ai_prose: list[dict] = []
        self.staged_events: list[dict] = []
        self.appeals: list[dict] = []
        self.escalation_tasks: list[dict] = []
        self.advisory_locks: list[str] = []
        self.on_advisory_lock = None
        self.now: datetime = FIXED_TIME
        self.executed: list[tuple[str, tuple]] = []
        # Optional simulated concurrent shred_envelope holding FOR UPDATE:
        # maps (tenant_id, person_ref, card_id) -> shredded_at timestamp that
        # commits when a reader blocks on FOR SHARE of the live DEK row.
        self.inflight_shreds: dict[tuple[str, str, str], datetime] = {}

    def transaction(self):
        return _FakeTransaction()

    def cursor(self):
        return _InMemoryCursor(self)


class _InMemoryCursor:
    def __init__(self, conn: _InMemorySpineConn):
        self._conn = conn
        self._rows: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql: str, params=()):
        self._conn.executed.append((sql, tuple(params)))
        norm = _norm_sql(sql)
        low = norm.lower()

        if (
            "spine.current_tenant()" in low
            or "current_setting('app.tenant_id', true)" in low
        ):
            self._rows = [(self._conn.session_tenant,)]
            return

        if "pg_advisory_xact_lock(" in low:
            key = params[0] if params else ""
            self._conn.advisory_locks.append(key)
            if self._conn.on_advisory_lock is not None:
                self._conn.on_advisory_lock(key)
            self._rows = [(None,)]
            return

        # worker._pending_cards query
        if "from spine.cards c" in low and "join spine.reports r" in low:
            content_mode = _sql_content_filter_mode(sql)
            if content_mode == "regexp_replace_0107":
                tenant_id, pattern_param, limit = params
            else:
                tenant_id, limit = params
                pattern_param = None
            filter_shred = _sql_filters_shredded_report_dek(sql)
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
                    if not _passes_content_filter(
                        rep["content_text"], content_mode, pattern=pattern_param
                    ):
                        continue
                    if filter_shred and self._has_shredded_dek(
                        tenant_id=rep["tenant_id"],
                        card_id=rep["card_id"],
                        person_ref=_canonical_person(rep["reporter_ref"]),
                        classes=("report_content",),
                    ):
                        continue
                    grouped.setdefault(
                        (card["created_at"], card["card_id"]), []
                    ).append(rep)
            out = []
            for (_created, card_id), reps in sorted(grouped.items()):
                reps_sorted = sorted(
                    reps, key=lambda r: (r["received_at"], r["report_id"])
                )
                out.append((card_id, [r["report_id"] for r in reps_sorted]))
            self._rows = out[:limit]
            return

        # prompts._reports query
        if "from spine.reports" in low and "content_text" in low:
            content_mode = _sql_content_filter_mode(sql)
            if content_mode == "regexp_replace_0107":
                tenant_id, card_id, pattern_param = params
            else:
                tenant_id, card_id = params
                pattern_param = None
            filter_shred = _sql_filters_shredded_report_dek(sql)
            matched = []
            for rep in self._conn.reports:
                if rep["tenant_id"] != tenant_id or rep["card_id"] != card_id:
                    continue
                if not _passes_content_filter(
                    rep["content_text"], content_mode, pattern=pattern_param
                ):
                    continue
                if filter_shred and self._has_shredded_dek(
                    tenant_id=rep["tenant_id"],
                    card_id=rep["card_id"],
                    person_ref=_canonical_person(rep["reporter_ref"]),
                    classes=("report_content",),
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
            excludes_all_shredded_received = (
                "c.base = 'received'" in low
                and "c.overlay = 'none'" in low
                and "from spine.reports r" in low
                and "from spine.dek_registry d" in low
                and "report_content" in low
                and "shredded_at is not null" in low
            )
            matched = []
            cutoff = self._conn.now - timedelta(minutes=mins)
            for card in self._conn.cards:
                if card["tenant_id"] != tenant_id:
                    continue
                if only not in ([], [card["card_id"]]):
                    continue
                if card["base"] not in bases:
                    continue
                if not (card["created_at"] < cutoff):
                    continue
                if any(
                    a["tenant_id"] == card["tenant_id"]
                    and a["card_id"] == card["card_id"]
                    and "uncovered_claim" in a.get("concerns", {})
                    for a in self._conn.appeals
                ):
                    continue
                if excludes_all_shredded_received:
                    overlay = card.get("overlay", "none")
                    card_reps = [
                        r
                        for r in self._conn.reports
                        if r["tenant_id"] == card["tenant_id"]
                        and r["card_id"] == card["card_id"]
                    ]
                    if (
                        card["base"] == "received"
                        and overlay == "none"
                        and card_reps
                        and all(
                            self._has_shredded_dek(
                                tenant_id=r["tenant_id"],
                                card_id=r["card_id"],
                                person_ref=_canonical_person(r["reporter_ref"]),
                                classes=("report_content",),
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
            exists = any(
                t["tenant_id"] == tenant_id
                and t["card_id"] == card_id
                and t["kind"] == kind
                and t["resolved_at"] is None
                for t in self._conn.escalation_tasks
            )
            if exists:
                self._rows = []
            else:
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

        # runs._prose_slice query
        if "select distinct card_id, reporter_ref from spine.reports" in low:
            tenant_id, ids = params
            seen = set()
            rows = []
            for rep in self._conn.reports:
                if rep["tenant_id"] == tenant_id and rep["report_id"] in ids:
                    key = (rep["card_id"], rep["reporter_ref"])
                    if key not in seen:
                        seen.add(key)
                        rows.append(key)
            self._rows = rows
            return

        # runs._slice_already_shredded query
        if "from spine.dek_registry" in low:
            if len(params) == 4:
                tenant_id, person_ref, sentinel, card_id = params
                matches_empty = "person_ref = ''" in low
            else:
                tenant_id, person_ref, card_id = params
                sentinel = None
                matches_empty = False
            classes = tuple(
                c
                for c in ("ai_prose", "report_content")
                if f"'{c}'" in low
            )
            locks_for_share = "for share" in low
            filters_shredded_in_where = "shredded_at is not null" in low

            matching = [
                d
                for d in self._conn.deks
                if d["tenant_id"] == tenant_id
                and d["card_id"] == card_id
                and (
                    d["person_ref"] == person_ref
                    or (
                        matches_empty
                        and sentinel == "anonymous"
                        and d["person_ref"] == ""
                    )
                )
                and d["data_class"] in classes
            ]
            # Under PG READ COMMITTED, only a FOR SHARE lock that visits the
            # live (shredded_at IS NULL) row waits for an in-flight FOR UPDATE
            # shred_envelope to commit and re-reads the committed shredded_at.
            if locks_for_share and not filters_shredded_in_where and matching:
                inflight = self._conn.inflight_shreds.pop(
                    (tenant_id, person_ref, card_id), None
                )
                if inflight is not None:
                    for d in matching:
                        d["shredded_at"] = inflight

            if filters_shredded_in_where:
                matching = [d for d in matching if d["shredded_at"] is not None]

            if low.startswith("select shredded_at from spine.dek_registry"):
                self._rows = [(d["shredded_at"],) for d in matching]
            else:
                self._rows = [(1,) for _ in matching]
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

        raise AssertionError(f"unexpected SQL in zero-DB fake: {norm}")

    def _has_shredded_dek(
        self,
        *,
        tenant_id: str,
        card_id: str,
        person_ref: str,
        classes: tuple[str, ...],
    ) -> bool:
        return any(
            d["tenant_id"] == tenant_id
            and d["card_id"] == card_id
            and d["person_ref"] == person_ref
            and d["data_class"] in classes
            and d["shredded_at"] is not None
            for d in self._conn.deks
        )

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class PendingCardsShredFilterContract(unittest.TestCase):
    """Seam 1: worker._pending_cards excludes shredded/blanked reports."""

    def test_excludes_all_shredded_cards_and_keeps_only_unshredded_refs(self):
        conn = _InMemorySpineConn(session_tenant=TENANT_A)

        card_named_shred = str(uuid.uuid4())
        card_anon_null_shred = str(uuid.uuid4())
        card_anon_lit_shred = str(uuid.uuid4())
        card_blank_only = str(uuid.uuid4())
        card_dek_shred_nonblank = str(uuid.uuid4())
        card_mixed = str(uuid.uuid4())
        card_clean_same_person = str(uuid.uuid4())
        card_foreign_shred = str(uuid.uuid4())

        for idx, cid in enumerate(
            (
                card_named_shred,
                card_anon_null_shred,
                card_anon_lit_shred,
                card_blank_only,
                card_dek_shred_nonblank,
                card_mixed,
                card_clean_same_person,
                card_foreign_shred,
            )
        ):
            conn.cards.append(
                {
                    "tenant_id": TENANT_A,
                    "card_id": cid,
                    "base": "received",
                    "created_at": datetime(2026, 9, 15, 14, idx, tzinfo=timezone.utc),
                }
            )

        rep_named = str(uuid.uuid4())
        rep_anon_null = str(uuid.uuid4())
        rep_anon_lit = str(uuid.uuid4())
        rep_blank = str(uuid.uuid4())
        rep_dek_only = str(uuid.uuid4())
        rep_mixed_shred = str(uuid.uuid4())
        rep_mixed_live = str(uuid.uuid4())
        rep_clean_other_card = str(uuid.uuid4())
        rep_foreign_shred = str(uuid.uuid4())

        conn.reports.extend(
            [
                # 1. Named reporter erased via shred_envelope
                {
                    "tenant_id": TENANT_A,
                    "card_id": card_named_shred,
                    "report_id": rep_named,
                    "reporter_ref": PERSON_A,
                    "content_text": "",
                    "received_at": FIXED_TIME,
                    "source_channel": "member_web",
                    "verification_tier": "authenticated_member",
                },
                # 2. Anonymous (NULL reporter_ref) erased via shred_envelope
                {
                    "tenant_id": TENANT_A,
                    "card_id": card_anon_null_shred,
                    "report_id": rep_anon_null,
                    "reporter_ref": None,
                    "content_text": "",
                    "received_at": FIXED_TIME,
                    "source_channel": "member_web",
                    "verification_tier": "unverified",
                },
                # 3. Literal 'anonymous' erased via shred_envelope
                {
                    "tenant_id": TENANT_A,
                    "card_id": card_anon_lit_shred,
                    "report_id": rep_anon_lit,
                    "reporter_ref": "anonymous",
                    "content_text": "",
                    "received_at": FIXED_TIME,
                    "source_channel": "member_web",
                    "verification_tier": "unverified",
                },
                # 4. Whitespace-only content with no DEK row
                {
                    "tenant_id": TENANT_A,
                    "card_id": card_blank_only,
                    "report_id": rep_blank,
                    "reporter_ref": PERSON_B,
                    "content_text": "   \n  ",
                    "received_at": FIXED_TIME,
                    "source_channel": "member_web",
                    "verification_tier": "unverified",
                },
                # 5. Shredded report_content DEK even if content_text not blanked
                {
                    "tenant_id": TENANT_A,
                    "card_id": card_dek_shred_nonblank,
                    "report_id": rep_dek_only,
                    "reporter_ref": None,
                    "content_text": "stale text whose DEK was shredded",
                    "received_at": FIXED_TIME,
                    "source_channel": "member_web",
                    "verification_tier": "unverified",
                },
                # 6. Mixed card: PERSON_A shredded, PERSON_B still live
                {
                    "tenant_id": TENANT_A,
                    "card_id": card_mixed,
                    "report_id": rep_mixed_shred,
                    "reporter_ref": PERSON_A,
                    "content_text": "",
                    "received_at": FIXED_TIME,
                    "source_channel": "member_web",
                    "verification_tier": "authenticated_member",
                },
                {
                    "tenant_id": TENANT_A,
                    "card_id": card_mixed,
                    "report_id": rep_mixed_live,
                    "reporter_ref": PERSON_B,
                    "content_text": "North stairwell handrail is loose.",
                    "received_at": LATER_TIME,
                    "source_channel": "member_web",
                    "verification_tier": "authenticated_member",
                },
                # 7. Same reporter PERSON_A on ANOTHER unshredded card
                {
                    "tenant_id": TENANT_A,
                    "card_id": card_clean_same_person,
                    "report_id": rep_clean_other_card,
                    "reporter_ref": PERSON_A,
                    "content_text": "East corridor light flickers.",
                    "received_at": FIXED_TIME,
                    "source_channel": "member_web",
                    "verification_tier": "authenticated_member",
                },
                # 8. Unshredded card where ANOTHER tenant has a shredded DEK
                {
                    "tenant_id": TENANT_A,
                    "card_id": card_foreign_shred,
                    "report_id": rep_foreign_shred,
                    "reporter_ref": PERSON_A,
                    "content_text": "West door opener stuck.",
                    "received_at": FIXED_TIME,
                    "source_channel": "member_web",
                    "verification_tier": "authenticated_member",
                },
            ]
        )

        conn.deks.extend(
            [
                {
                    "tenant_id": TENANT_A,
                    "card_id": card_named_shred,
                    "person_ref": PERSON_A,
                    "data_class": "report_content",
                    "shredded_at": FIXED_TIME,
                },
                {
                    "tenant_id": TENANT_A,
                    "card_id": card_anon_null_shred,
                    "person_ref": "anonymous",
                    "data_class": "report_content",
                    "shredded_at": FIXED_TIME,
                },
                {
                    "tenant_id": TENANT_A,
                    "card_id": card_anon_lit_shred,
                    "person_ref": "anonymous",
                    "data_class": "report_content",
                    "shredded_at": FIXED_TIME,
                },
                {
                    "tenant_id": TENANT_A,
                    "card_id": card_dek_shred_nonblank,
                    "person_ref": "anonymous",
                    "data_class": "report_content",
                    "shredded_at": FIXED_TIME,
                },
                {
                    "tenant_id": TENANT_A,
                    "card_id": card_mixed,
                    "person_ref": PERSON_A,
                    "data_class": "report_content",
                    "shredded_at": FIXED_TIME,
                },
                {
                    "tenant_id": TENANT_A,
                    "card_id": card_mixed,
                    "person_ref": PERSON_B,
                    "data_class": "report_content",
                    "shredded_at": None,
                },
                {
                    "tenant_id": TENANT_A,
                    "card_id": card_clean_same_person,
                    "person_ref": PERSON_A,
                    "data_class": "report_content",
                    "shredded_at": None,
                },
                {
                    "tenant_id": TENANT_B,
                    "card_id": card_foreign_shred,
                    "person_ref": PERSON_A,
                    "data_class": "report_content",
                    "shredded_at": FIXED_TIME,
                },
            ]
        )

        picked = dict(worker._pending_cards(conn, tenant_id=TENANT_A, limit=50))
        self.assertEqual(
            picked,
            {
                card_mixed: [f"report:{rep_mixed_live}"],
                card_clean_same_person: [f"report:{rep_clean_other_card}"],
                card_foreign_shred: [f"report:{rep_foreign_shred}"],
            },
            "_pending_cards must exclude all-shredded/blank cards and keep "
            "only unshredded report refs on mixed cards",
        )


class PromptsShredFilterContract(unittest.TestCase):
    """Seam 2: understand/prompts._reports & prompts_for exclude erased input."""

    def test_reports_skips_shredded_and_blank_rows_on_mixed_card(self):
        conn = _InMemorySpineConn(session_tenant=TENANT_A)
        card_id = str(uuid.uuid4())
        rep_shred = str(uuid.uuid4())
        rep_dek_shred = str(uuid.uuid4())
        rep_live = str(uuid.uuid4())

        conn.reports.extend(
            [
                {
                    "tenant_id": TENANT_A,
                    "card_id": card_id,
                    "report_id": rep_shred,
                    "reporter_ref": PERSON_A,
                    "content_text": "",
                    "received_at": FIXED_TIME,
                    "source_channel": "member_web",
                    "verification_tier": "authenticated_member",
                },
                {
                    "tenant_id": TENANT_A,
                    "card_id": card_id,
                    "report_id": rep_dek_shred,
                    "reporter_ref": None,
                    "content_text": "erased anonymous words",
                    "received_at": FIXED_TIME,
                    "source_channel": "member_web",
                    "verification_tier": "unverified",
                },
                {
                    "tenant_id": TENANT_A,
                    "card_id": card_id,
                    "report_id": rep_live,
                    "reporter_ref": PERSON_B,
                    "content_text": "East elevator stopped on floor two.",
                    "received_at": LATER_TIME,
                    "source_channel": "member_web",
                    "verification_tier": "authenticated_member",
                },
            ]
        )
        conn.deks.extend(
            [
                {
                    "tenant_id": TENANT_A,
                    "card_id": card_id,
                    "person_ref": PERSON_A,
                    "data_class": "report_content",
                    "shredded_at": FIXED_TIME,
                },
                {
                    "tenant_id": TENANT_A,
                    "card_id": card_id,
                    "person_ref": "anonymous",
                    "data_class": "report_content",
                    "shredded_at": FIXED_TIME,
                },
                {
                    "tenant_id": TENANT_A,
                    "card_id": card_id,
                    "person_ref": PERSON_B,
                    "data_class": "report_content",
                    "shredded_at": None,
                },
            ]
        )

        blocks = P._reports(conn, card_id)
        self.assertEqual(len(blocks), 1)
        self.assertIn("East elevator stopped on floor two.", blocks[0])
        self.assertNotIn("erased anonymous words", blocks[0])
        self.assertNotIn('"""\n  \n  """', blocks[0])

        built = P.prompts_for(
            conn,
            card_id,
            "u1",
            {},
            taxonomy_release="issue-taxonomy/v0",
            graph_release=None,
        )
        self.assertIn("East elevator stopped on floor two.", built.user)
        self.assertNotIn('"""\n  \n  """', built.user)

    def test_all_shredded_card_returns_no_blocks_and_prompts_for_refuses(self):
        conn = _InMemorySpineConn(session_tenant=TENANT_A)
        card_id = str(uuid.uuid4())
        conn.reports.append(
            {
                "tenant_id": TENANT_A,
                "card_id": card_id,
                "report_id": str(uuid.uuid4()),
                "reporter_ref": PERSON_A,
                "content_text": "",
                "received_at": FIXED_TIME,
                "source_channel": "member_web",
                "verification_tier": "authenticated_member",
            }
        )
        conn.deks.append(
            {
                "tenant_id": TENANT_A,
                "card_id": card_id,
                "person_ref": PERSON_A,
                "data_class": "report_content",
                "shredded_at": FIXED_TIME,
            }
        )

        self.assertEqual(P._reports(conn, card_id), [])
        with self.assertRaises(ValueError) as raised:
            P.prompts_for(
                conn,
                card_id,
                "u1",
                {},
                taxonomy_release="issue-taxonomy/v0",
                graph_release=None,
            )
        self.assertIn(card_id, str(raised.exception))

    def test_prompts_sql_uses_0107_clause_1_visibility_not_ascii_btrim_or_backslash_s(self):
        """P1 visibility contract: SQL in prompts._reports and worker._pending_cards
        must use 0107 clause (1) regexp_replace matching reasons.has_visible_character
        so U+200B / U+202E never split Python vs SQL while lawful multi-line
        reports remain accepted."""
        conn = _InMemorySpineConn(session_tenant=TENANT_A)
        card_ws = str(uuid.uuid4())
        card_zwsp = str(uuid.uuid4())
        card_rlo = str(uuid.uuid4())
        card_multiline = str(uuid.uuid4())
        card_vis_plus_zwsp = str(uuid.uuid4())

        for idx, (cid, text) in enumerate(
            (
                (card_ws, "\t\n  \r"),
                (card_zwsp, "\u200b"),
                (card_rlo, "\u202e"),
                (card_multiline, "Smoke in north hall\nSecond floor doorway"),
                (card_vis_plus_zwsp, "Door latch stuck\u200b"),
            )
        ):
            conn.cards.append(
                {
                    "tenant_id": TENANT_A,
                    "card_id": cid,
                    "base": "received",
                    "created_at": datetime(2026, 9, 15, 14, idx, tzinfo=timezone.utc),
                }
            )
            conn.reports.append(
                {
                    "tenant_id": TENANT_A,
                    "card_id": cid,
                    "report_id": str(uuid.uuid4()),
                    "reporter_ref": PERSON_A,
                    "content_text": text,
                    "received_at": FIXED_TIME,
                    "source_channel": "member_web",
                    "verification_tier": "authenticated_member",
                }
            )

        # 0107 clause (1) constant must match migration 0107 byte for byte.
        mig_0107 = (
            pathlib.Path(__file__).resolve().parents[3]
            / "db/migrations/0107_a_stated_line_must_be_visible.sql"
        ).read_text(encoding="utf-8")
        m = re.search(
            r"SELECT regexp_replace\(t, '([^']+)', '', 'g'\) <> ''", mig_0107
        )
        self.assertIsNotNone(m)
        self.assertEqual(
            getattr(reasons, "SQL_INVISIBLE_CHARS_REGEX", None),
            m.group(1),
            "reasons.SQL_INVISIBLE_CHARS_REGEX must match 0107 clause (1) byte-for-byte",
        )

        # worker._pending_cards must exclude whitespace, ZWSP (\u200b), and RLO (\u202e),
        # while keeping multi-line visible text and visible-plus-invisible text.
        pending = dict(worker._pending_cards(conn, tenant_id=TENANT_A, limit=50))
        self.assertNotIn(card_ws, pending)
        self.assertNotIn(
            card_zwsp,
            pending,
            "worker._pending_cards selected a ZWSP (\\u200b)-only report",
        )
        self.assertNotIn(
            card_rlo,
            pending,
            "worker._pending_cards selected an RLO (\\u202e)-only report",
        )
        self.assertIn(card_multiline, pending)
        self.assertIn(card_vis_plus_zwsp, pending)

        # prompts._reports must apply the exact same 0107 clause-(1) SQL filter.
        for invisible_card in (card_ws, card_zwsp, card_rlo):
            self.assertEqual(P._reports(conn, invisible_card), [])
            with self.assertRaises(ValueError):
                P.prompts_for(
                    conn,
                    invisible_card,
                    "u1",
                    {},
                    taxonomy_release="issue-taxonomy/v0",
                    graph_release=None,
                )
        self.assertEqual(len(P._reports(conn, card_multiline)), 1)
        self.assertEqual(len(P._reports(conn, card_vis_plus_zwsp)), 1)

        report_queries = [
            _norm_sql(sql).lower()
            for sql, _params in conn.executed
            if "from spine.reports" in sql.lower()
            or ("from spine.cards c" in sql.lower() and "join spine.reports r" in sql.lower())
        ]
        self.assertGreaterEqual(len(report_queries), 2)
        for q in report_queries:
            self.assertEqual(_sql_content_filter_mode(q), "regexp_replace_0107")


class RunsPostErasureDekContract(unittest.TestCase):
    """Seam 3: _slice_already_shredded & record_step refuse new ai_prose DEK."""

    def test_slice_already_shredded_covers_report_content_and_ai_prose_and_tenant(self):
        card_id = str(uuid.uuid4())
        conn = _InMemorySpineConn(session_tenant=TENANT_A)
        conn.deks.append(
            {
                "tenant_id": TENANT_A,
                "card_id": card_id,
                "person_ref": PERSON_A,
                "data_class": "report_content",
                "shredded_at": FIXED_TIME,
            }
        )

        self.assertTrue(
            R._slice_already_shredded(conn, TENANT_A, PERSON_A, card_id),
            "_slice_already_shredded must return True when report_content "
            "is shredded even before any ai_prose DEK exists",
        )
        self.assertFalse(
            R._slice_already_shredded(conn, TENANT_A, PERSON_B, card_id),
            "erasing PERSON_A must not mark PERSON_B shredded on the same card",
        )
        # Anonymous sentinel normalization for None / "" / "anonymous"
        anon_card = str(uuid.uuid4())
        conn.deks.append(
            {
                "tenant_id": TENANT_A,
                "card_id": anon_card,
                "person_ref": "anonymous",
                "data_class": "report_content",
                "shredded_at": FIXED_TIME,
            }
        )
        for sentinel in (None, "", "anonymous"):
            self.assertTrue(
                R._slice_already_shredded(conn, TENANT_A, sentinel, anon_card),
                f"anonymous sentinel {sentinel!r} must match shredded 'anonymous' DEK",
            )

        # Tenant guard enforced directly on _slice_already_shredded
        wrong_conn = _InMemorySpineConn(session_tenant=TENANT_B)
        with self.assertRaises(ValueError):
            R._slice_already_shredded(wrong_conn, TENANT_A, PERSON_A, card_id)

    def test_record_step_does_not_mint_ai_prose_dek_after_report_content_shred(self):
        conn = _InMemorySpineConn(session_tenant=TENANT_A)
        card_id = str(uuid.uuid4())
        rep_a = str(uuid.uuid4())
        rep_b = str(uuid.uuid4())
        conn.reports.extend(
            [
                {
                    "tenant_id": TENANT_A,
                    "card_id": card_id,
                    "report_id": rep_a,
                    "reporter_ref": PERSON_A,
                    "content_text": "",
                    "received_at": FIXED_TIME,
                    "source_channel": "member_web",
                    "verification_tier": "authenticated_member",
                },
                {
                    "tenant_id": TENANT_A,
                    "card_id": card_id,
                    "report_id": rep_b,
                    "reporter_ref": PERSON_B,
                    "content_text": "Corridor light is out.",
                    "received_at": FIXED_TIME,
                    "source_channel": "member_web",
                    "verification_tier": "authenticated_member",
                },
            ]
        )
        # Only report_content is shredded for PERSON_A; NO ai_prose DEK exists!
        conn.deks.append(
            {
                "tenant_id": TENANT_A,
                "card_id": card_id,
                "person_ref": PERSON_A,
                "data_class": "report_content",
                "shredded_at": FIXED_TIME,
            }
        )

        minted = []

        def fake_ensure_envelope(*args, **kwargs):
            minted.append(kwargs)
            return str(uuid.uuid4()), b"\x11" * 32

        claim = C.U1Relevance(
            rationale="paraphrase that must not mint an ai_prose envelope",
            confidence=0.85,
            campus_relevant=True,
            emergency_like=False,
            person_implicating=False,
        )

        with mock.patch.object(R, "ensure_envelope", side_effect=fake_ensure_envelope):
            R.record_step(
                conn,
                tenant_id=TENANT_A,
                card_id=card_id,
                step="u1",
                model_id="m-fictional",
                model_version="v1",
                prompt="prompt-a",
                input_refs=[f"report:{rep_a}"],
                source_refs=[f"report:{rep_a}"],
                response=claim,
            )

        self.assertEqual(
            minted,
            [],
            "record_step minted a fresh unshredded ai_prose DEK after "
            "report_content erasure had already completed",
        )
        self.assertEqual(conn.ai_prose, [], "no spine.ai_prose row may be stored")
        self.assertNotIn("_prose_commitment", conn.ai_runs[-1]["output"])
        self.assertIn("rationale", conn.ai_runs[-1]["output"]["_prose_withheld"])

        # Control: PERSON_B on the same card is NOT shredded, so their ai_prose
        # DEK and prose row MUST still be created.
        with mock.patch.object(R, "ensure_envelope", side_effect=fake_ensure_envelope):
            R.record_step(
                conn,
                tenant_id=TENANT_A,
                card_id=card_id,
                step="u1",
                model_id="m-fictional",
                model_version="v1",
                prompt="prompt-b",
                input_refs=[f"report:{rep_b}"],
                source_refs=[f"report:{rep_b}"],
                response=claim,
            )
        self.assertEqual(len(minted), 1)
        self.assertEqual(minted[0]["person_ref"], PERSON_B)
        self.assertEqual(minted[0]["data_class"], "ai_prose")
        self.assertEqual(len(conn.ai_prose), 1)
        self.assertIn("_prose_commitment", conn.ai_runs[-1]["output"])

    def test_slice_already_shredded_locks_for_share_against_concurrent_shred(self):
        """P0 MVCC race contract: _slice_already_shredded must lock slice rows
        FOR SHARE without filtering shredded_at IS NOT NULL in SQL, so a
        concurrent shred_envelope holding FOR UPDATE forces record_step to wait
        and observe the committed shredded_at instead of minting an unshredded
        ai_prose DEK."""
        conn = _InMemorySpineConn(session_tenant=TENANT_A)
        card_id = str(uuid.uuid4())
        rep_a = str(uuid.uuid4())
        conn.reports.append(
            {
                "tenant_id": TENANT_A,
                "card_id": card_id,
                "report_id": rep_a,
                "reporter_ref": PERSON_A,
                "content_text": "Stairwell smoke detector chirping.",
                "received_at": FIXED_TIME,
                "source_channel": "member_web",
                "verification_tier": "authenticated_member",
            }
        )
        # Live report_content DEK currently being shredded in-flight (FOR UPDATE
        # held by another tx, not yet committed).
        conn.deks.append(
            {
                "tenant_id": TENANT_A,
                "card_id": card_id,
                "person_ref": PERSON_A,
                "data_class": "report_content",
                "shredded_at": None,
            }
        )
        conn.inflight_shreds[(TENANT_A, PERSON_A, card_id)] = LATER_TIME

        minted = []

        def fake_ensure_envelope(*args, **kwargs):
            minted.append(kwargs)
            return str(uuid.uuid4()), b"\x22" * 32

        claim = C.U1Relevance(
            rationale="paraphrase racing an in-flight shred_envelope",
            confidence=0.91,
            campus_relevant=True,
            emergency_like=False,
            person_implicating=False,
        )

        with mock.patch.object(R, "ensure_envelope", side_effect=fake_ensure_envelope):
            R.record_step(
                conn,
                tenant_id=TENANT_A,
                card_id=card_id,
                step="u1",
                model_id="m-fictional",
                model_version="v1",
                prompt="prompt-race",
                input_refs=[f"report:{rep_a}"],
                source_refs=[f"report:{rep_a}"],
                response=claim,
            )

        dek_queries = [
            _norm_sql(sql).lower()
            for sql, _params in conn.executed
            if "from spine.dek_registry" in sql.lower()
        ]
        self.assertEqual(len(dek_queries), 1)
        self.assertIn("for share", dek_queries[0])
        self.assertNotIn("shredded_at is not null", dek_queries[0])
        self.assertEqual(
            minted,
            [],
            "record_step did not block on FOR SHARE against in-flight "
            "shred_envelope and minted a surviving unshredded ai_prose DEK",
        )
        self.assertEqual(conn.ai_prose, [])
        self.assertNotIn("_prose_commitment", conn.ai_runs[-1]["output"])

    def test_shred_envelope_and_slice_check_share_canonical_lock_order(self):
        """P1 AB-BA deadlock contract: shred_envelope's initial coordinate lookup
        must NOT take an unsorted FOR UPDATE lock on dek_id before locking the
        slice in ORDER BY data_class FOR UPDATE; both shred_envelope and
        _slice_already_shredded must acquire all dek_registry locks strictly in
        canonical ORDER BY data_class ASC order, and an empty locked slice must
        still raise ValueError naming dek_id."""
        card_id = str(uuid.uuid4())
        report_dek = str(uuid.uuid4())
        ai_prose_dek = str(uuid.uuid4())
        recorded_sql: list[str] = []

        class _ShredTraceCursor:
            def __init__(self, *, empty_slice: bool = False):
                self._empty_slice = empty_slice
                self._rows: list[tuple] = []
                self.rowcount = 0

            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, tb):
                return False

            def execute(self, sql: str, params=()):
                norm = _norm_sql(sql)
                low = norm.lower()
                recorded_sql.append(norm)
                if "spine.current_tenant()" in low:
                    self._rows = [(TENANT_A,)]
                    return
                if "pg_advisory_xact_lock(" in low or "pg_advisory_xact_lock_shared(" in low:
                    self._rows = [(None,)]
                    return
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
                if low.startswith("select person_ref, card_id from spine.dek_registry"):
                    self._rows = [(PERSON_A, card_id)]
                    return
                if low.startswith("select dek_id, data_class from spine.dek_registry"):
                    self._rows = (
                        []
                        if self._empty_slice
                        else [(ai_prose_dek, "ai_prose"), (report_dek, "report_content")]
                    )
                    return
                if low.startswith("update spine.reports") or low.startswith("update spine.ai_prose"):
                    self.rowcount = 1
                    self._rows = []
                    return
                if low.startswith("update spine.dek_registry"):
                    self.rowcount = 2
                    self._rows = []
                    return
                raise AssertionError(f"unexpected SQL in shred trace: {norm}")

            def fetchone(self):
                return self._rows[0] if self._rows else None

            def fetchall(self):
                return list(self._rows)

        class _ShredTraceConn:
            def __init__(self, *, empty_slice: bool = False):
                self._empty_slice = empty_slice

            def transaction(self):
                return _FakeTransaction()

            def cursor(self):
                return _ShredTraceCursor(empty_slice=self._empty_slice)

        E.shred_envelope(_ShredTraceConn(), tenant_id=TENANT_A, dek_id=report_dek)

        coord_sql = [
            s.lower()
            for s in recorded_sql
            if s.lower().startswith("select person_ref, card_id from spine.dek_registry")
        ]
        slice_sql = [
            s.lower()
            for s in recorded_sql
            if s.lower().startswith("select dek_id, data_class from spine.dek_registry")
        ]
        self.assertEqual(len(coord_sql), 1)
        self.assertEqual(len(slice_sql), 1)
        self.assertNotIn(
            "for update",
            coord_sql[0],
            "shred_envelope coordinate lookup must not lock dek_id FOR UPDATE "
            "before ORDER BY data_class FOR UPDATE (causes AB-BA deadlock with "
            "runs._slice_already_shredded on U2-U8)",
        )
        self.assertIn("order by data_class for update", slice_sql[0])

        # Verify runs._slice_already_shredded uses the identical ORDER BY data_class
        # canonical order under FOR SHARE.
        conn_check = _InMemorySpineConn(session_tenant=TENANT_A)
        R._slice_already_shredded(conn_check, TENANT_A, PERSON_A, card_id)
        runs_dek_sql = [
            _norm_sql(sql).lower()
            for sql, _params in conn_check.executed
            if "from spine.dek_registry" in sql.lower()
        ]
        self.assertEqual(len(runs_dek_sql), 1)
        self.assertIn("order by data_class for share", runs_dek_sql[0])

        # Defensive error parity: if the locked slice comes back empty,
        # shred_envelope still raises ValueError naming dek_id.
        with self.assertRaises(ValueError) as caught:
            E.shred_envelope(
                _ShredTraceConn(empty_slice=True),
                tenant_id=TENANT_A,
                dek_id=report_dek,
            )
        self.assertIn(report_dek, str(caught.exception))

    def test_advisory_xact_lock_taken_before_dek_read_in_shred_runs_and_ensure(self):
        """P0 MVCC LockRows shred-bypass contract:
        shred_envelope, runs._slice_already_shredded, and envelope.ensure_envelope
        must all acquire the SAME deterministic pg_advisory_xact_lock on
        (tenant_id, canonical_person_ref, card_id) BEFORE reading spine.dek_registry,
        so an in-flight record_step inserting a new ai_prose DEK commits before
        shred_envelope takes its slice snapshot."""
        card_id = str(uuid.uuid4())
        report_dek = str(uuid.uuid4())
        ai_prose_dek = str(uuid.uuid4())

        # Simulate MVCC LockRows bypass: ai_prose DEK is uncommitted until the
        # advisory lock is acquired (representing record_step committing first).
        # If shred_envelope omits pg_advisory_xact_lock before its slice SELECT,
        # it sees only report_content and leaves ai_prose unshredded!
        committed_classes = [(report_dek, "report_content")]
        scrubbed_classes: list[str] = []
        shredded_ids: list[str] = []
        shred_ops: list[tuple[str, tuple]] = []

        class _MvccShredCursor:
            def __init__(self):
                self._rows: list[tuple] = []
                self.rowcount = 0

            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, tb):
                return False

            def execute(self, sql: str, params=()):
                norm = _norm_sql(sql)
                low = norm.lower()
                shred_ops.append((low, tuple(params)))
                if "spine.current_tenant()" in low:
                    self._rows = [(TENANT_A,)]
                    return
                if "pg_advisory_xact_lock_shared(" in low:
                    self._rows = [(None,)]
                    return
                if "pg_advisory_xact_lock(" in low:
                    # In-flight record_step finishes and commits ai_prose while
                    # shred_envelope waits on the slice advisory lock.
                    if (ai_prose_dek, "ai_prose") not in committed_classes:
                        committed_classes.insert(0, (ai_prose_dek, "ai_prose"))
                    self._rows = [(None,)]
                    return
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
                if low.startswith("select person_ref, card_id from spine.dek_registry"):
                    self._rows = [(PERSON_A, card_id)]
                    return
                if low.startswith("select dek_id, data_class from spine.dek_registry"):
                    self._rows = list(committed_classes)
                    return
                if low.startswith("update spine.reports"):
                    scrubbed_classes.append("report_content")
                    self.rowcount = 1
                    self._rows = []
                    return
                if low.startswith("update spine.ai_prose"):
                    scrubbed_classes.append("ai_prose")
                    self.rowcount = 1
                    self._rows = []
                    return
                if low.startswith("update spine.dek_registry"):
                    shredded_ids.extend(params[2])
                    self.rowcount = len(params[2])
                    self._rows = []
                    return
                raise AssertionError(f"unexpected SQL in MVCC shred trace: {norm}")

            def fetchone(self):
                return self._rows[0] if self._rows else None

            def fetchall(self):
                return list(self._rows)

        class _MvccShredConn:
            def transaction(self):
                return _FakeTransaction()

            def cursor(self):
                return _MvccShredCursor()

        E.shred_envelope(_MvccShredConn(), tenant_id=TENANT_A, dek_id=report_dek)

        lock_indices = [
            i for i, (low, _p) in enumerate(shred_ops) if "pg_advisory_xact_lock(" in low
        ]
        slice_indices = [
            i
            for i, (low, _p) in enumerate(shred_ops)
            if low.startswith("select dek_id, data_class from spine.dek_registry")
        ]
        self.assertEqual(
            len(lock_indices),
            1,
            "shred_envelope must acquire pg_advisory_xact_lock on the slice",
        )
        self.assertLess(
            lock_indices[0],
            slice_indices[0],
            "shred_envelope must acquire pg_advisory_xact_lock BEFORE reading dek_registry slice",
        )
        self.assertEqual(
            scrubbed_classes,
            ["ai_prose", "report_content"],
            "shred_envelope missed ai_prose committed by concurrent record_step",
        )
        self.assertEqual(set(shredded_ids), {ai_prose_dek, report_dek})
        shred_lock_key = shred_ops[lock_indices[0]][1][0]

        # 2. runs._slice_already_shredded must take the EXACT same lock key
        # BEFORE reading spine.dek_registry.
        conn_runs = _InMemorySpineConn(session_tenant=TENANT_A)
        R._slice_already_shredded(conn_runs, TENANT_A, PERSON_A, card_id)
        runs_lock_idx = [
            i
            for i, (sql, _p) in enumerate(conn_runs.executed)
            if "pg_advisory_xact_lock(" in sql.lower()
        ]
        runs_dek_idx = [
            i
            for i, (sql, _p) in enumerate(conn_runs.executed)
            if "from spine.dek_registry" in sql.lower()
        ]
        self.assertEqual(
            len(runs_lock_idx),
            1,
            "runs._slice_already_shredded must acquire pg_advisory_xact_lock",
        )
        self.assertLess(runs_lock_idx[0], runs_dek_idx[0])
        self.assertEqual(
            conn_runs.advisory_locks[0],
            shred_lock_key,
            "runs._slice_already_shredded and shred_envelope must lock the exact same slice key",
        )

        # 3. ensure_envelope must ALSO acquire the exact same slice advisory lock
        # before reading/inserting spine.dek_registry.
        ensure_ops: list[tuple[str, tuple]] = []

        class _EnsureCursor:
            def __init__(self):
                self._rows: list[tuple] = []

            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, tb):
                return False

            def execute(self, sql: str, params=()):
                low = _norm_sql(sql).lower()
                ensure_ops.append((low, tuple(params)))
                if "spine.current_tenant()" in low:
                    self._rows = [(TENANT_A,)]
                elif "pg_advisory_xact_lock(" in low:
                    self._rows = [(None,)]
                elif low.startswith(
                    "select dek_id, wrapped_dek, shredded_at from spine.dek_registry"
                ):
                    self._rows = [(ai_prose_dek, b"\x01" * 32, None)]
                else:
                    raise AssertionError(f"unexpected SQL in ensure_envelope trace: {low}")

            def fetchone(self):
                return self._rows[0] if self._rows else None

        class _EnsureConn:
            def transaction(self):
                return _FakeTransaction()

            def cursor(self):
                return _EnsureCursor()

        E.ensure_envelope(
            _EnsureConn(),
            tenant_id=TENANT_A.upper(),
            person_ref=PERSON_A,
            data_class="ai_prose",
            card_id=card_id.upper(),
        )
        ensure_lock_idx = [
            i for i, (low, _p) in enumerate(ensure_ops) if "pg_advisory_xact_lock(" in low
        ]
        ensure_dek_idx = [
            i
            for i, (low, _p) in enumerate(ensure_ops)
            if "from spine.dek_registry" in low
        ]
        self.assertEqual(len(ensure_lock_idx), 1)
        self.assertLess(ensure_lock_idx[0], ensure_dek_idx[0])
        self.assertEqual(
            ensure_ops[ensure_lock_idx[0]][1][0],
            shred_lock_key,
            "ensure_envelope must lock the exact same normalized slice key (case-insensitive UUID)",
        )

        # 4. Anonymous sentinel normalization + isolation across persons/cards.
        conn_anon = _InMemorySpineConn(session_tenant=TENANT_A)
        for sentinel in (None, "", "anonymous"):
            R._slice_already_shredded(conn_anon, TENANT_A, sentinel, card_id)
        self.assertEqual(
            len(set(conn_anon.advisory_locks)),
            1,
            "None, '', and 'anonymous' must share the exact same advisory lock key",
        )
        self.assertNotEqual(conn_anon.advisory_locks[0], shred_lock_key)

    def test_lock_slice_canonicalizes_all_pg_uuid_spellings(self):
        """P0 UUID canonicalization contract: _lock_slice must compute the EXACT
        same advisory lock key whether tenant_id / card_id arrive as canonical
        hyphenated, uppercase, hyphenless, braced, whitespace-padded, or
        uuid.UUID objects — matching PostgreSQL uuid and assert_session_tenant."""
        card_uuid = uuid.uuid4()
        card_str = str(card_uuid)
        tenant_uuid = uuid.UUID(TENANT_A)

        def lock_key_for(t_val, c_val):
            keys: list[str] = []

            class _CapCur:
                def execute(self, sql, params=()):
                    self.sql = sql
                    keys.append(params[0])

            E._lock_slice(
                _CapCur(),
                tenant_id=t_val,
                person_ref=PERSON_A,
                card_id=c_val,
            )
            return keys[0]

        canonical_key = lock_key_for(TENANT_A, card_str)

        tenant_variants = [
            TENANT_A,
            TENANT_A.upper(),
            TENANT_A.replace("-", ""),
            TENANT_A.replace("-", "").upper(),
            "{" + TENANT_A + "}",
            "  " + TENANT_A + "\t\n ",
            "  {" + TENANT_A.replace("-", "").upper() + "}  ",
            tenant_uuid,
        ]
        card_variants = [
            card_str,
            card_str.upper(),
            card_str.replace("-", ""),
            card_str.replace("-", "").upper(),
            "{" + card_str + "}",
            "  " + card_str + "\t\n ",
            "  {" + card_str.replace("-", "").upper() + "}  ",
            card_uuid,
        ]

        for t_var in tenant_variants:
            for c_var in card_variants:
                with self.subTest(tenant=t_var, card=c_var):
                    self.assertEqual(
                        lock_key_for(t_var, c_var),
                        canonical_key,
                        f"_lock_slice split advisory key for tenant={t_var!r}, card={c_var!r}",
                    )

        # None card_id (card-less slice) must remain distinct and canonicalize tenant_id.
        cardless_key = lock_key_for(TENANT_A, None)
        self.assertNotEqual(cardless_key, canonical_key)
        for t_var in tenant_variants:
            with self.subTest(tenant=t_var, card=None):
                self.assertEqual(lock_key_for(t_var, None), cardless_key)


class StaleClockShredExclusionContract(unittest.TestCase):
    """P1 stale-clock loop contract: escalation.sweep_stale excludes all-shredded
    received (overlay='none') cards past 240m while keeping non-shredded, mixed,
    bare, and active-overlay cards on the waiting clock."""

    def test_all_shredded_received_none_overlay_excluded_while_controls_escalate(self):
        conn = _InMemorySpineConn(session_tenant=TENANT_A)
        conn.now = FIXED_TIME
        old_created = FIXED_TIME - timedelta(minutes=300)

        card_all_shred_named = str(uuid.uuid4())
        card_all_shred_anon = str(uuid.uuid4())
        card_all_shred_multi = str(uuid.uuid4())
        card_live_received = str(uuid.uuid4())
        card_mixed_received = str(uuid.uuid4())
        card_bare_received = str(uuid.uuid4())
        card_shred_engaged = str(uuid.uuid4())

        for cid, overlay in (
            (card_all_shred_named, "none"),
            (card_all_shred_anon, "none"),
            (card_all_shred_multi, "none"),
            (card_live_received, "none"),
            (card_mixed_received, "none"),
            (card_bare_received, "none"),
            (card_shred_engaged, "engaged"),
        ):
            conn.cards.append(
                {
                    "tenant_id": TENANT_A,
                    "card_id": cid,
                    "base": "received",
                    "overlay": overlay,
                    "created_at": old_created,
                    "stale_pending": False,
                }
            )

        def add_rep(cid, reporter, text, shredded: bool):
            conn.reports.append(
                {
                    "tenant_id": TENANT_A,
                    "card_id": cid,
                    "report_id": str(uuid.uuid4()),
                    "reporter_ref": reporter,
                    "content_text": text,
                    "received_at": old_created,
                    "source_channel": "member_web",
                    "verification_tier": "authenticated_member" if reporter else "unverified",
                }
            )
            conn.deks.append(
                {
                    "tenant_id": TENANT_A,
                    "card_id": cid,
                    "person_ref": reporter or "anonymous",
                    "data_class": "report_content",
                    "shredded_at": FIXED_TIME if shredded else None,
                }
            )

        add_rep(card_all_shred_named, PERSON_A, "", shredded=True)
        add_rep(card_all_shred_anon, None, "", shredded=True)
        add_rep(card_all_shred_multi, PERSON_A, "", shredded=True)
        add_rep(card_all_shred_multi, PERSON_B, "", shredded=True)
        add_rep(card_live_received, PERSON_A, "West gate jammed.", shredded=False)
        add_rep(card_mixed_received, PERSON_A, "", shredded=True)
        add_rep(card_mixed_received, PERSON_B, "Water leak in lobby.", shredded=False)
        add_rep(card_shred_engaged, PERSON_A, "", shredded=True)

        out = escalation.sweep_stale(conn, tenant_id=TENANT_A, now=FIXED_TIME)
        escalated_cards = {
            t["card_id"]
            for t in conn.escalation_tasks
            if t["kind"] == "card_waiting_received"
        }

        self.assertNotIn(
            card_all_shred_named,
            escalated_cards,
            "all-shredded received (overlay='none') named card opened card_waiting_received",
        )
        self.assertNotIn(
            card_all_shred_anon,
            escalated_cards,
            "all-shredded received (overlay='none') anonymous card opened card_waiting_received",
        )
        self.assertNotIn(
            card_all_shred_multi,
            escalated_cards,
            "multi-report all-shredded received card opened card_waiting_received",
        )
        self.assertEqual(
            escalated_cards,
            {
                card_live_received,
                card_mixed_received,
                card_bare_received,
                card_shred_engaged,
            },
            "non-shredded, mixed, bare, and active-overlay received cards must still escalate",
        )
        self.assertEqual(out["card_tasks"], 4)


if __name__ == "__main__":
    unittest.main()
