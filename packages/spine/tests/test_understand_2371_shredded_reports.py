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

from datetime import datetime, timezone
import json
import pathlib
import re
import sys
import unittest
from unittest import mock
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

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


def _sql_content_filter_mode(sql: str) -> str:
    """Distinguish PG POSIX regex `~ '\\S'` from 1-arg `btrim(...)` (ASCII space only)."""
    norm = _norm_sql(sql)
    low = norm.lower()
    if "r.content_text ~ '\\s'" in low or "content_text ~ '\\s'" in low:
        return "regex"
    if "btrim(r.content_text) <> ''" in low or "btrim(r.content_text) != ''" in low:
        return "btrim_ascii_space"
    if "r.content_text <> ''" in low or "r.content_text != ''" in low:
        return "non_empty"
    return "none"


def _passes_content_filter(text: str | None, mode: str) -> bool:
    val = text or ""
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

        # worker._pending_cards query
        if "from spine.cards c" in low and "join spine.reports r" in low:
            tenant_id, limit = params
            content_mode = _sql_content_filter_mode(sql)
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
                    if not _passes_content_filter(rep["content_text"], content_mode):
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
            tenant_id, card_id = params
            content_mode = _sql_content_filter_mode(sql)
            filter_shred = _sql_filters_shredded_report_dek(sql)
            matched = []
            for rep in self._conn.reports:
                if rep["tenant_id"] != tenant_id or rep["card_id"] != card_id:
                    continue
                if not _passes_content_filter(rep["content_text"], content_mode):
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
            tenant_id, person_ref, card_id = params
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
                and d["person_ref"] == person_ref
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

    def test_prompts_sql_uses_regex_non_whitespace_not_ascii_only_btrim(self):
        """P1 PG btrim contract: SQL in prompts._reports must reject newline/tab
        whitespace via `~ '\\S'`, matching Python str.strip()."""
        conn = _InMemorySpineConn(session_tenant=TENANT_A)
        card_id = str(uuid.uuid4())
        conn.reports.append(
            {
                "tenant_id": TENANT_A,
                "card_id": card_id,
                "report_id": str(uuid.uuid4()),
                "reporter_ref": PERSON_A,
                "content_text": "\t\n  \r",
                "received_at": FIXED_TIME,
                "source_channel": "member_web",
                "verification_tier": "authenticated_member",
            }
        )
        self.assertEqual(P._reports(conn, card_id), [])
        report_queries = [
            _norm_sql(sql).lower()
            for sql, _params in conn.executed
            if "from spine.reports" in sql.lower()
        ]
        self.assertEqual(len(report_queries), 1)
        self.assertEqual(_sql_content_filter_mode(report_queries[0]), "regex")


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


if __name__ == "__main__":
    unittest.main()
